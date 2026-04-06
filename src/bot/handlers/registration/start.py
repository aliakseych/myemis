from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.registration.router import router
from src.bot.states.registration_states import RegistrationStates


@router.message(Command("start"), StateFilter(None))
async def start(message: Message, state: FSMContext):
    """Start registration."""

    await state.set_state(RegistrationStates.cred_login)

    text = ("Welcome to MyEMIS!\n\nMyEMIS system helps you to see your marks and "
            "GPA changes live in Telegram - without the need to login into EMIS "
            "app\n\nTo register, firstly enter your EMIS login ID (number)")

    await message.answer(text)
