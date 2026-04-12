from aiogram.filters import Command
from aiogram.types import Message

from src.bot.handlers.users.router import router
from src.bot.utils.mark_notifications import build_mark_notifications
from src.services.user import UserService


@router.message(Command("update"))
async def update(message: Message, user_service: UserService):
    """Manually updating the marks."""

    await message.reply("Starting manual update!")

    user = await user_service.get_user_by_telegram_id(message.from_user.id)
    new_marks = await user_service.get_user_new_marks(message.from_user.id)
    texts = build_mark_notifications(user, new_marks)

    if not texts:
        await message.answer("No new marks has been found")
        return

    for text in texts:
        await message.answer(text)