from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.registration.router import router
from src.bot.keyboards import subjects_selector
from src.bot.states.registration_states import RegistrationStates
from src.services.user import UserService


@router.message(RegistrationStates.cred_password)
async def password(message: Message, state: FSMContext, user_service: UserService):
    """Getting the student's password and verifying the student account."""

    student_password = message.text
    login_id = await state.get_value("login_id")

    is_valid = await user_service.verify_credentials(
        login=login_id, password=student_password)

    if not is_valid:
        text = ("Sorry! Your password isn't valid!\n\nPlease, input your password "
                "again, or use /back to input login again")
        await message.answer(text)
        return

    subjects = await user_service.get_user_subjects(login=login_id,
                                                    password=student_password)

    # updating state data
    await state.update_data(student_password=student_password, chosen_subjects=[],
                            subjects=[
                                subject.model_dump(mode="json") for subject in subjects
                            ])
    await state.set_state(RegistrationStates.choose_lessons)

    # trying deleting login and password messages
    # login
    login_message_id = await state.get_value("login_message_id")
    try:
        await message.bot.delete_message(chat_id=message.chat.id,
                                         message_id=int(login_message_id))
    except:
        pass
    # password
    try:
        await message.bot.delete_message(chat_id=message.chat.id,
                                         message_id=message.message_id)
    except:
        pass

    keyboard = subjects_selector.create(subjects=subjects, chosen_subjects=[])
    text = ("Thanks! I've deleted the login and password in our chat history - for "
            "your security and anonymity\n\nNow, please select subjects, you want to "
            "receive notifications for - you can always change it in the settings")
    await message.answer(text, reply_markup=keyboard)
