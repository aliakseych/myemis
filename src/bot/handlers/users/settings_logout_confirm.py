from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from src.bot.callbacks.settings import SettingsAction
from src.bot.handlers.users.router import router
from src.bot.keyboards import settings_logout_confirm as logout_confirm_kb
from src.bot.states.registration_states import SettingsStates
from src.services.user import UserService

LOGOUT_ROUNDS = 3


@router.callback_query(SettingsStates.logout_confirm, SettingsAction.filter(F.action == "confirm_logout"))
async def logout_confirm(callback: CallbackQuery, state: FSMContext,
                         user_service: UserService):
    """Advance or complete the logout confirmation."""

    data = await state.get_data()
    current_round: int = data["round"]

    if current_round < LOGOUT_ROUNDS:
        next_round = current_round + 1
        keyboard, correct_phrase = logout_confirm_kb.create()
        await state.update_data(round=next_round, correct_phrase=correct_phrase)

        await callback.message.edit_text(
            f"⚠️ Are you sure? ({next_round}/{LOGOUT_ROUNDS})\n\n"
            f"Read carefully and press the right button.",
            reply_markup=keyboard
        )
    else:
        await state.clear()
        await callback.message.edit_text("👋 Logged out. Use /start to register again.")
        await user_service.delete_user(callback.from_user.id)