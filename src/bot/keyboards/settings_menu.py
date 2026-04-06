from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardMarkup, InlineKeyboardBuilder

from src.bot.callbacks.settings import SettingsAction


def create() -> InlineKeyboardMarkup:
    """Main settings menu keyboard."""

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📚 Change subjects",
            callback_data=SettingsAction(action="change_subjects").pack()
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🚪 Logout",
            callback_data=SettingsAction(action="logout").pack()
        )
    )
    return builder.as_markup()