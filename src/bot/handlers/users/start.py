from aiogram.filters import Command, StateFilter
from aiogram.types import Message

from src.bot.handlers.users.router import router

@router.message(Command("start"), StateFilter(None))
async def start(message: Message):
    """User's menu"""

    text = ("Hey! Nothing here now\n\nYou can update your marks manually with /update "
            "or wait to auto-update")
    await message.answer(text)
