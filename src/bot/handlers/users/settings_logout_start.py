from aiogram import F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from src.bot.callbacks.settings import SettingsAction
from src.bot.handlers.users.router import router
from src.bot.keyboards import settings_logout_confirm
from src.bot.states.registration_states import SettingsStates

LOGOUT_ROUNDS = 3


@router.callback_query(SettingsAction.filter(F.action == "logout"), StateFilter(None))
async def logout_start(callback: CallbackQuery, state: FSMContext):
    """Begin logout confirmation flow."""

    keyboard, correct_phrase = settings_logout_confirm.create()
    await state.set_state(SettingsStates.logout_confirm)
    await state.update_data(round=1, correct_phrase=correct_phrase)

    await callback.message.edit_text(
        f"⚠️ Are you sure you want to log out? (1/{LOGOUT_ROUNDS})\n\n"
        f"Read carefully and press the right button.",
        reply_markup=keyboard
    )