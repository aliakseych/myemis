from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from src.bot.callbacks.subject_select import SubjectSelector
from src.bot.handlers.users.router import router
from src.bot.states.registration_states import SettingsStates
from src.services.user import UserService


@router.callback_query(SettingsStates.change_subjects, SubjectSelector.filter(F.submit))
async def change_subjects_submit(callback: CallbackQuery, state: FSMContext,
                                 user_service: UserService):
    """Save updated subjects of interest."""

    chosen_subjects: list[int] = await state.get_value("chosen_subjects")
    await state.clear()

    await user_service.update_subjects_of_interest(
        telegram_id=callback.from_user.id,
        subjects_of_interest=chosen_subjects
    )
    await callback.message.edit_text("✅ Subjects updated!")