from enum import Enum

from pydantic import BaseModel


class MarkType(Enum):
    """Mark type (daily mark or exams)."""

    # finals
    YAKINUY = "YAKINUY"

    # midterms
    ORALIQ = "ORALIQ"

    # daily
    JORIY = "JORIY"


class Mark(BaseModel):
    """Subject Mark (rating)."""

    date: str # dd.mm.yyyy

    type: MarkType | str

    rating: int
