from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from src.bot.callbacks.settings import SettingsAction
from src.bot.handlers.users.router import router
from src.bot.keyboards import settings_menu


@router.callback_query(SettingsAction.filter(F.action == "cancel"))
async def settings_cancel(callback: CallbackQuery, state: FSMContext):
    """Cancel any settings flow and return to menu."""

    await state.clear()
    await callback.message.edit_text("⚙️ Settings", reply_markup=settings_menu.create())