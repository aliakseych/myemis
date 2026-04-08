from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.registration.router import router
from src.bot.states.registration_states import RegistrationStates

_MIN_GPA = 0.0
_MAX_GPA = 5.0


@router.message(RegistrationStates.choose_min_gpa)
async def choose_gpa(message: Message, state: FSMContext):
    """Choosing min gpa."""

    try:
        min_gpa = float(message.text)
    except ValueError:
        await message.answer(
            "Minimal GPA should be a floating point number, like 4.3 or 4.7.\n"
            "Please, try again"
        )
        return

    if not (_MIN_GPA <= min_gpa <= _MAX_GPA):
        await message.answer(
            f"Minimal GPA should be between {_MIN_GPA} and {_MAX_GPA}.\n"
            "Please, try again"
        )
        return

    await state.update_data(min_gpa=min_gpa)
    await state.set_state(RegistrationStates.choose_min_mark)

    await message.answer(
        "Okay! Now, the same but for the marks - if you get a mark below some "
        "point (but integer this time) - you will be notified.\n\nFormat: 5 "
        "OR 4 OR 3\nImportant note: 5 - captures 2, 3 and 4; 4 - captures 2 "
        "and 3; 3 - captures only 2"
    )