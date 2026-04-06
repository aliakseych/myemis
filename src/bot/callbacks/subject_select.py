from aiogram.filters.callback_data import CallbackData


class SubjectSelector(CallbackData, prefix="lesson_selector"):
    """Class for lesson selector in preferences."""

    subject_id: int = -1

    set_selected_state_to: bool = False

    # asks to submit the form
    submit: bool = False
