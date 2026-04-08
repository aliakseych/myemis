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

    access_token, subjects = await user_service.verify_and_get_subjects(
        login=login_id, password=student_password
    )

    if access_token is None:
        await message.answer(
            "Sorry! Your password isn't valid!\n\nPlease, input your password "
            "again, or use /back to input login again"
        )
        return

    # Encrypt password via Vault Transit before touching FSM — plaintext never hits Redis
    password_enc = user_service.vault_client.encrypt_password(student_password)

    await state.update_data(
        password_enc=password_enc,
        access_token=access_token,
        chosen_subjects=[],
        subjects=[subject.model_dump(mode="json") for subject in subjects]
    )
    await state.set_state(RegistrationStates.choose_lessons)

    # Trying to delete login and password messages from chat history
    login_message_id = await state.get_value("login_message_id")
    try:
        await message.bot.delete_message(chat_id=message.chat.id,
                                         message_id=int(login_message_id))
    except Exception:
        pass
    try:
        await message.bot.delete_message(chat_id=message.chat.id,
                                         message_id=message.message_id)
    except Exception:
        pass

    keyboard = subjects_selector.create(subjects=subjects, chosen_subjects=[])
    await message.answer(
        "Thanks! I've deleted the login and password in our chat history - for "
        "your security and anonymity\n\nNow, please select subjects, you want to "
        "receive notifications for - you can always change it in the settings",
        reply_markup=keyboard
    )