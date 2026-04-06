from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.registration.router import router
from src.bot.states.registration_states import RegistrationStates



@router.message(RegistrationStates.choose_min_gpa)
async def choose_gpa(message: Message, state: FSMContext):
    """Choosing min gpa."""

    try:
        min_gpa = float(message.text)
        await state.update_data(min_gpa=min_gpa)
        await state.set_state(RegistrationStates.choose_min_mark)

        text = ("Okay! Now, the same but for the marks - if you get a mark below some "
                "point (but integer this time) - you will be notified.\n\nFormat: 5 "
                "OR 4 OR 3\nImportant note: 5 - captures 2, 3 and 4; 4 - captures 2 "
                "and 3; 3 - captures only 2")

        await message.answer(text)
    except:
        text = ("Minimal GPA should be in floating point number form, like 4.3 or "
                "4.7.\nPlease, try again")
        await message.answer(text)
