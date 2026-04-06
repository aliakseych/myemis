import hashlib
import uuid_utils

from src.domain.subject import Subject
from src.domain.user import User
from src.infrastructure.emis.client import EMISClient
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
            except:
                pass

        return user

    async def get_user_subjects(self, login: str, password: str) -> list[Subject]:
        """Get lessons of a user."""
        access_token = await self.emis_client.login(login=login, password=password)

        return await self.emis_client.get_subjects(
            access_token=access_token
        )

    async def verify_credentials(self, login: str, password: str) -> bool:
        """Verifying the user in EMIS by credentials."""

        try:
            await self.emis_client.login(login=login, password=password)
            return True
        except:
            return False

    async def create_user(
            self,
            telegram_id: int,
            login: str,
            password: str,
            min_gpa: float = 4.3,
            min_mark: int = 4,
            subjects_of_interest: list[int] = None
    ) -> str:
        """Creating new user."""
        login_hash = hashlib.sha256(login.encode('utf-8')).hexdigest()
        user_id = str(uuid_utils.uuid7())

        # Creating secret in the vault
        access_token = await self.emis_client.login(login=login, password=password)
        vault_secret = {
            "login": login,
            "password": password,
            "access_token": access_token
        }
        self.vault_client.create_secret(
            path=login_hash, secret=vault_secret
        )

        if subjects_of_interest is None:
            subjects_of_interest = []

        # Creating the user in the database
        subjects = await self.emis_client.get_subjects_with_marks(
            access_token=access_token,
            subjects_ids=subjects_of_interest
        )
        user = User(
            id=user_id,
            emis_login_hash=login_hash,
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
            self.vault_client.delete_secret(path=user.emis_login_hash)
            await self.repository.delete_by_telegram_id(telegram_id)

    async def update_subjects_of_interest(
            self, telegram_id: int, subjects_of_interest: list[int]
    ) -> None:
        """Updating the user's subjects of interest."""
        user = await self.get_user_by_telegram_id(telegram_id)
        user.subjects_of_interest = subjects_of_interest
        await self.repository.update_by_emis_login_hash(
            emis_login_hash=user.emis_login_hash,
            data=user.model_dump(by_alias=True)
        )

    async def get_user_new_marks(self, telegram_id: int) -> list[Subject]:
        """Getting only the new marks of user and updating the database."""

        # getting the user
        user = await self.get_user_by_telegram_id(telegram_id=telegram_id)
        vault_secret = self.vault_client.get_secret(path=user.emis_login_hash)
        access_token = vault_secret.get("access_token")

        # updating the subjects
        new_subjects: dict[str, Subject] = \
            await self.emis_client.get_subjects_with_marks(
                access_token=access_token,
                subjects_ids=user.subjects_of_interest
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

            # If this subject has updates, store the delta
            if delta_marks or delta_ratings:
                new_data.append(Subject(
                    subject_id=fresh_subject.subject_id,
                    subject_name=fresh_subject.subject_name,
                    marks=delta_marks,
                    semesters_ratings=delta_ratings
                ))

        # 4. Update the DB state if any changes were found
        if new_data:
            # Directly assign the dict
            user.subjects = new_subjects
            await self.repository.update_by_emis_login_hash(
                emis_login_hash=user.emis_login_hash,
                data=user.model_dump(by_alias=True)
            )

        return new_data