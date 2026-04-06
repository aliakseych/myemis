from aiogram.filters import Command
from aiogram.types import Message

from src.bot.handlers.users.router import router
from src.domain.mark import Mark
from src.services.user import UserService


@router.message(Command("update"))
async def update(message: Message, user_service: UserService):
    """Manually updating the marks."""

    await message.reply("Starting manual update!")

    user = await user_service.get_user_by_telegram_id(message.from_user.id)
    new_marks = await user_service.get_user_new_marks(message.from_user.id)

    for subject in new_marks:
        semesters_marks: dict[str, list[Mark]] = subject.marks or {}
        semesters_ratings: dict[str, int | None] = subject.semesters_ratings or {}

        for sem, rating in semesters_ratings.items():
            if rating is not None and rating < user.min_gpa:
                text = (f"⚠️ GPA {subject.subject_name} (semester "
                        f"{sem}) - {round(rating, 2)} (preferred -"
                        f" {user.min_gpa})")
                await message.answer(text)

        for sem, marks in semesters_marks.items():
            for mark in marks:
                if mark.rating < user.min_mark:
                    text = (f"⚠️ Rating {subject.subject_name} ({mark.date})"
                            f"\n\nType: {mark.type} NAZORATI\nMark: {mark.rating}")
                    await message.answer(text)

    if len(new_marks) == 0:
        await message.answer("No new marks has been found")
