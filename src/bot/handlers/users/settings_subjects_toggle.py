from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from src.bot.callbacks.subject_select import SubjectSelector
from src.bot.handlers.users.router import router
from src.bot.keyboards import subjects_selector
from src.bot.states.registration_states import SettingsStates
from src.domain.subject import Subject


@router.callback_query(SettingsStates.change_subjects, SubjectSelector.filter(F.subject_id.is_not(-1)))
async def change_subject_toggle(callback: CallbackQuery, state: FSMContext,
                                callback_data: SubjectSelector):
    """Toggle a subject on/off."""

    chosen_subjects: list[int] = await state.get_value("chosen_subjects")

    if not callback_data.set_selected_state_to:
        chosen_subjects.remove(callback_data.subject_id)
    else:
        chosen_subjects.append(callback_data.subject_id)

    subjects_data = await state.get_value("subjects")
    await state.update_data(chosen_subjects=chosen_subjects)

    keyboard = subjects_selector.create(
        subjects=[Subject(**s) for s in subjects_data],
        chosen_subjects=chosen_subjects
    )
    try:
        await callback.message.edit_reply_markup(reply_markup=keyboard)
    except Exception:
        pass