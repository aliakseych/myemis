from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardMarkup, InlineKeyboardBuilder

from src.bot.callbacks.subject_select import SubjectSelector
from src.domain.subject import Subject


def create(subjects: list[Subject], chosen_subjects: list[int]) -> InlineKeyboardMarkup:
    """Creating selector for subjects."""

    builder = InlineKeyboardBuilder()

    for subject in subjects:
        set_selected_state_to = True
        text = f"❌ {subject.subject_name}"
        if subject.subject_id in chosen_subjects:
            text = f"✅ {subject.subject_name}"
            set_selected_state_to = False

        callback_data = SubjectSelector(subject_id=subject.subject_id,
                                        set_selected_state_to=set_selected_state_to)

        # adding each subj button
        builder.row(
            InlineKeyboardButton(
                text=text,
                callback_data=callback_data.pack()
            )
        )

    # adding submit button
    builder.row(
        InlineKeyboardButton(
            text="Submit",
            callback_data=SubjectSelector(submit=True).pack()
        )
    )

    return builder.as_markup()
