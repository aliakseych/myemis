from aiogram.filters.callback_data import CallbackData


class SettingsAction(CallbackData, prefix="settings"):
    """Callback for settings menu actions."""

    # "logout" | "change_subjects" | "confirm_logout" | "cancel"
    action: str