import uuid_utils

from src.domain.subject import Subject
from src.domain.user import User
from src.infrastructure.emis.client import EMISClient
from src.infrastructure.emis.exceptions import EMISAuthError
from src.infrastructure.mongodb.repositories.users.repository import UserRepository
from src.infrastructure.vault.client import VaultClient


class UserService:
    """User service."""

    def __init__(self, repository: UserRepository, vault_client: VaultClient,
                 emis_client: EMISClient):
        """Initializing the User service."""
        self.repository = repository
        self.vault_client = vault_client
        self.emis_client = emis_client

    async def get_user_by_telegram_id(self, telegram_id: int) -> User:
        """Getting user by his telegram id."""

        data = await self.repository.get_by_telegram_id(telegram_id)

        user = None
        if data:
            try:
                user = User(**data)
            except Exception:
                pass

        return user

    async def verify_and_get_subjects(
            self, login: str, password: str
    ) -> tuple[str, list[Subject]] | tuple[None, None]:
        """Login to EMIS once, return (access_token, subjects) or (None, None) on failure."""

        try:
            access_token = await self.emis_client.login(login=login, password=password)
            subjects = await self.emis_client.get_subjects(access_token=access_token)
            return access_token, subjects
        except Exception:
            return None, None

    async def create_user(
            self,
            telegram_id: int,
            login: str,
            password_enc: str,
            access_token: str,
            min_gpa: float = 4.3,
            min_mark: int = 4,
            subjects_of_interest: list[int] = None
    ) -> str:
        """Creating new user."""

        vault_creds_uuid = str(uuid_utils.uuid7())
        vault_path = f"users/{vault_creds_uuid}"
        user_id = str(uuid_utils.uuid7())

        # Storing encrypted credentials in Vault
        self.vault_client.create_secret(
            path=vault_path,
            secret={
                "login": login,
                "password_enc": password_enc,
                "access_token": access_token,
            }
        )

        if subjects_of_interest is None:
            subjects_of_interest = []

        subjects = await self.emis_client.get_subjects_with_marks(
            access_token=access_token,
            subjects_ids=subjects_of_interest
        )
        user = User(
            id=user_id,
            vault_creds_uuid=vault_creds_uuid,
            telegram_id=telegram_id,
            subjects=subjects,
            subjects_of_interest=subjects_of_interest,
            min_gpa=min_gpa,
            min_mark=min_mark
        )
        await self.repository.create(data=user.model_dump(by_alias=True))

        return user_id

    async def delete_user(self, telegram_id: int) -> None:
        """Deleting user from database and Vault."""

        user = await self.get_user_by_telegram_id(telegram_id)
        if user:
            self.vault_client.delete_secret(path=f"users/{user.vault_creds_uuid}")
            await self.repository.delete_by_telegram_id(telegram_id)

    async def update_subjects_of_interest(
            self, telegram_id: int, subjects_of_interest: list[int]
    ) -> None:
        """Updating the user's subjects of interest."""

        user = await self.get_user_by_telegram_id(telegram_id)
        user.subjects_of_interest = subjects_of_interest
        await self.repository.update_by_vault_creds_uuid(
            vault_creds_uuid=user.vault_creds_uuid,
            data=user.model_dump(by_alias=True)
        )

    async def _with_fresh_token(self, user: User, call):
        """Execute an EMIS API call with the stored token.

        If the call fails (e.g. token expired), decrypts the stored password,
        re-authenticates, updates the token in Vault, and retries once.
        """

        vault_path = f"users/{user.vault_creds_uuid}"
        vault_secret = self.vault_client.get_secret(path=vault_path)

        try:
            return await call(vault_secret["access_token"])
        except EMISAuthError:
            password = self.vault_client.decrypt_password(vault_secret["password_enc"])
            access_token = await self.emis_client.login(
                login=vault_secret["login"], password=password
            )
            vault_secret["access_token"] = access_token
            self.vault_client.create_secret(path=vault_path, secret=vault_secret)
            return await call(access_token)

    async def get_user_new_marks(self, telegram_id: int) -> list[Subject]:
        """Convenience wrapper for the /update handler - fetches user then delegates."""

        user = await self.get_user_by_telegram_id(telegram_id=telegram_id)
        return await self.get_new_marks_for_user(user)

    async def get_new_marks_for_user(self, user: User) -> list[Subject]:
        """Getting only the new marks of a user and updating the database.

        Accepts an already-fetched User object to avoid a redundant DB query
        (used by the notifier which loads all users upfront).
        """

        new_subjects: dict[str, Subject] = await self._with_fresh_token(
            user,
            lambda token: self.emis_client.get_subjects_with_marks(
                access_token=token,
                subjects_ids=user.subjects_of_interest
            )
        )

        new_data: list[Subject] = []

        for subj_id, fresh_subject in new_subjects.items():
            old_subject = user.subjects.get(subj_id)

            # if new
            if not old_subject:
                new_data.append(fresh_subject)
                continue

            delta_marks = {}
            delta_ratings = {}

            # Check for new marks per semester
            for sem, fresh_marks in fresh_subject.marks.items():
                old_marks = old_subject.marks.get(sem, [])
                old_marks_set = {(m.date, m.rating, m.type) for m in old_marks}

                added_marks = [
                    m for m in fresh_marks
                    if (m.date, m.rating, m.type) not in old_marks_set
                ]

                if added_marks:
                    delta_marks[sem] = added_marks

            # Check for updated semester total ratings
            for sem, fresh_total in fresh_subject.semesters_ratings.items():
                old_total = old_subject.semesters_ratings.get(sem)
                if fresh_total != old_total and fresh_total is not None:
                    delta_ratings[sem] = fresh_total

            if delta_marks or delta_ratings:
                new_data.append(Subject(
                    subject_id=fresh_subject.subject_id,
                    subject_name=fresh_subject.subject_name,
                    marks=delta_marks,
                    semesters_ratings=delta_ratings
                ))

        if new_data:
            user.subjects = new_subjects
            await self.repository.update_by_vault_creds_uuid(
                vault_creds_uuid=user.vault_creds_uuid,
                data=user.model_dump(by_alias=True)
            )

        return new_data
