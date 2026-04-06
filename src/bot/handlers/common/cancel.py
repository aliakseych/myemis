from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.common.router import router


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    """Canceling any state"""

    await state.clear()

    text = "Successfully cancelled current state!"
    await message.answer(text)
