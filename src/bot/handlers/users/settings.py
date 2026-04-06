from aiogram.filters import Command, StateFilter
from aiogram.types import Message

from src.bot.handlers.users.router import router
from src.bot.keyboards import settings_menu


@router.message(Command("settings"), StateFilter(None))
async def settings(message: Message):
    """User's settings menu."""

    await message.answer("⚙️ Settings", reply_markup=settings_menu.create())