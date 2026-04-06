from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from src.bot.callbacks.subject_select import SubjectSelector
from src.bot.handlers.registration.router import router
from src.bot.keyboards import subjects_selector
from src.bot.states.registration_states import RegistrationStates
from src.domain.subject import Subject


@router.callback_query(RegistrationStates.choose_lessons,
                       SubjectSelector.filter(F.submit))
async def submit_subjects(callback: CallbackQuery, state: FSMContext):
    """Submitting subjects, asking about min gpa."""

    await state.set_state(RegistrationStates.choose_min_gpa)

    text = ("Thanks!\n\nNow, please select your minimal GPA of interest - that means, "
            "that if your GPA on subjects of interest falls below this point - you "
            "will get a notification.\n\nFormat: 4 OR 4.3 OR 4.75")

    # Removing the keyboard
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(text)


@router.callback_query(RegistrationStates.choose_lessons,
                       SubjectSelector.filter(F.subject_id.is_not(-1)))
async def change_subject_state(callback: CallbackQuery, state: FSMContext,
                               callback_data: SubjectSelector):
    """Setting subject state to true or false."""

    chosen_subjects: list[int] = await state.get_value("chosen_subjects")

    # either removing or adding subject, depending on the status
    if not callback_data.set_selected_state_to:
        chosen_subjects.remove(callback_data.subject_id)
    else:
        chosen_subjects.append(callback_data.subject_id)

    subjects = await state.get_value("subjects")
    await state.update_data(chosen_subjects=chosen_subjects)
    keyboard = subjects_selector.create(
        subjects=[Subject(**subject) for subject in subjects],
        chosen_subjects=chosen_subjects
    )
    # don't throw error if message isn't modified
    try:
        await callback.message.edit_reply_markup(reply_markup=keyboard)
    except:
        pass