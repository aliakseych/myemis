from src.domain.subject import Subject
from src.domain.user import User


def build_mark_notifications(user: User, new_marks: list[Subject]) -> list[str]:
    """Build notification texts for new marks that match the user's alert criteria.

    Used by both the manual /update handler and the notifier microservice.
    """

    texts = []

    for subject in new_marks:
        semesters_marks = subject.marks or {}
        semesters_gpas = subject.semesters_gpas or {}
        semesters_ratings = subject.semesters_ratings or {}

        for sem, rating in semesters_gpas.items():
            if rating is not None and rating < user.min_gpa:
                texts.append(
                    f"⚠️ GPA '{subject.subject_name}' (semester {sem})"
                    f" - {round(rating, 2)} (preferred - {user.min_gpa})"
                )

        for sem, rating in semesters_ratings.items():
            if rating is not None and rating < user.min_gpa:
                texts.append(
                    f"⚠️ Semester Mark '{subject.subject_name}' (semester {sem})"
                    f" - {round(rating, 2)} (preferred - {user.min_gpa})"
                )

        for sem, marks in semesters_marks.items():
            for mark in marks:
                if mark.rating < user.min_mark:
                    texts.append(
                        f"⚠️ Rating '{subject.subject_name}' ({mark.date})"
                        f"\n\nType: {mark.type} NAZORATI\nMark: {mark.rating}"
                    )

    return texts