from pydantic import BaseModel, Field

from src.domain.subject import Subject


class User(BaseModel):
    """User (student) model."""

    id: str = Field(serialization_alias="_id") # uuid v7

    telegram_id: int

    emis_login_hash: str # hash of login, password is retrieved via Vault

    subjects: dict[str, Subject]

    subjects_of_interest: list[int] = [] # list of subject IDs

    min_gpa: float = 4.3 # below that level - user receives a warning

    min_mark: float = 4 # below that level - user receives a warning