from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.registration.router import router
from src.bot.states.registration_states import RegistrationStates
from src.bot.utils.notify_admin import notify_admin
from src.services.user import UserService

_MIN_MARK = 1
_MAX_MARK = 5


@router.message(RegistrationStates.choose_min_mark)
async def choose_mark(message: Message, state: FSMContext, user_service: UserService,
                      bot: Bot):
    """Choosing min mark."""

    try:
        min_mark = int(message.text)
    except ValueError:
        await message.answer(
            "Minimal Mark should be an integer, like 5, 4 or 3.\n"
            "Please, try again"
        )
        return

    if not (_MIN_MARK <= min_mark <= _MAX_MARK):
        await message.answer(
            f"Minimal Mark should be between {_MIN_MARK} and {_MAX_MARK}.\n"
            "Please, try again"
        )
        return

    data = await state.get_data()

    try:
        await user_service.create_user(
            telegram_id=message.from_user.id,
            login=data.get("login_id"),
            password_enc=data.get("password_enc"),
            access_token=data.get("access_token"),
            min_gpa=data.get("min_gpa"),
            min_mark=min_mark,
            subjects_of_interest=data.get("chosen_subjects")
        )

        await state.clear()

        await message.answer(
            "You have been successfully registered!\n\nMarks will be updated "
            "throughout the day by the system, and you will receive the notification"
        )

    except Exception as e:
        await notify_admin(bot, context="registration/min_mark", error=e)
        await message.answer(
            "Sorry, an internal error occurred during registration.\n"
            "Our team has been notified. Please try again later."
        )