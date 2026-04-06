from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.registration.router import router
from src.bot.states.registration_states import RegistrationStates
from src.services.user import UserService


@router.message(RegistrationStates.choose_min_mark)
async def choose_mark(message: Message, state: FSMContext, user_service: UserService):
    """Choosing min mark."""

    try:
        _ = int(message.text)
    except:
        text = ("Minimal Mark should be in integer number form, like 5, 4 or 3.\n"
                "Please, try again")
        await message.answer(text)
        return


    min_mark = int(message.text)
    data = await state.get_data()

    try:
        await user_service.create_user(
            telegram_id=message.from_user.id,
            login=data.get("login_id"),
            password=data.get("student_password"),
            min_gpa=data.get("min_gpa"),
            min_mark=min_mark,
            subjects_of_interest=data.get("chosen_subjects")
        )

        await state.clear()

        text = ("You have been successfully registered!\n\nMarks will be updated "
                "throughout the day by the system, and you will receive the notification")
        await message.answer(text)

    except Exception as e:
        # don't clear the state, to debug later
        text = (f"Sorry, error has occurred on your registration in the database: "
                f"{e}\n\nPlease, contact @megaplov to investigate further")
        await message.answer(text)
