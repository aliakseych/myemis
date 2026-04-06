from pydantic import BaseModel

from src.domain.mark import Mark


class Subject(BaseModel):
    """Lyceum subject with marks, for each semester."""

    subject_id: int

    subject_name: str # selected by priority if available: english, russian, uzbek

    marks: dict[str, list[Mark]] # semester_id: marks

    semesters_ratings: dict[str, int | None]

    semesters_gpas: dict[str, float | None] = {} # recalculated at each request
