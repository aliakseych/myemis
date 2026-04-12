from aiogram import F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from src.bot.callbacks.settings import SettingsAction
from src.bot.handlers.users.router import router
from src.bot.keyboards import subjects_selector
from src.bot.states.registration_states import SettingsStates
from src.services.user import UserService


@router.callback_query(SettingsAction.filter(F.action == "change_subjects"),
                       StateFilter(None))
async def change_subjects_start(callback: CallbackQuery, state: FSMContext,
                                user_service: UserService):
    """Show subject selector."""

    user = await user_service.get_user_by_telegram_id(callback.from_user.id)
    vault_secret = user_service.vault_client.get_secret(
        path="users/"+user.vault_creds_uuid)
    subjects = await user_service.emis_client.get_subjects(
        access_token=vault_secret.get("access_token")
    )

    await state.set_state(SettingsStates.change_subjects)
    await state.update_data(
        subjects=[s.model_dump() for s in subjects],
        chosen_subjects=list(user.subjects_of_interest)
    )

    keyboard = subjects_selector.create(
        subjects=subjects,
        chosen_subjects=user.subjects_of_interest
    )
    await callback.message.edit_text("📚 Select subjects of interest:",
                                     reply_markup=keyboard)
