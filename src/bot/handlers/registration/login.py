from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.registration.router import router
from src.bot.states.registration_states import RegistrationStates


@router.message(RegistrationStates.cred_login)
async def login(message: Message, state: FSMContext):
    """Getting the student's login."""

    try:
        # trying to see if it's integer
        login_id = int(message.text)
        # storing data, login_message_id to remove login later
        await state.update_data(login_id=str(login_id),
                                login_message_id=message.message_id)
        await state.set_state(RegistrationStates.cred_password)

        text = ("Next, you will need to send your password to EMIS\n\n"
                "⚠️ Warning: we can't make a 100% guarantee the data will "
                "ALWAYS be safe, but we had implemented the safety mechanisms, "
                "which are used in Banks and other big companies and governments to "
                "secure data (secure vaults, encrypted data, anonymized profiles and "
                "other) - which give pretty bold security. \n\n🔍 MyEMIS is fully "
                "opensource (https://github.com/aliakseych/myemis), so you can check "
                "it out.\n\n"
                "✅ We also use and trust MyEMIS ourselves, but don't have direct "
                "access to your and ours data\n\n❗️ For your security - all "
                "credentials will be removed from the chat with bot, and couldn't be "
                "retrieved later")

        await message.answer(text)

    except:
        text = "Your login should be an integer!\nPlease, try again"
        await message.answer(text)

