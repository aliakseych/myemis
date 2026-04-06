import random

from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardMarkup, InlineKeyboardBuilder

from src.bot.callbacks.settings import SettingsAction


_CONFIRM_PHRASES = [
    "Yes, log me out",
    "I want to log out",
    "Confirm logout",
    "Yes, remove my account",
]

_DENY_PHRASES = [
    "No, keep me in",
    "Don't log me out",
    "Cancel, stay",
    "No, nevermind",
    "Keep my account",
]


def create() -> tuple[InlineKeyboardMarkup, str]:
    """Logout confirmation keyboard with 1 confirm + 2 decoy buttons in random order.

    Returns the keyboard and the correct phrase so the handler can verify the click.
    """

    confirm_phrase = random.choice(_CONFIRM_PHRASES)
    deny_phrases = random.sample(_DENY_PHRASES, 2)

    buttons = [
        InlineKeyboardButton(
            text=confirm_phrase,
            callback_data=SettingsAction(action="confirm_logout").pack()
        ),
        InlineKeyboardButton(
            text=deny_phrases[0],
            callback_data=SettingsAction(action="cancel").pack()
        ),
        InlineKeyboardButton(
            text=deny_phrases[1],
            callback_data=SettingsAction(action="cancel").pack()
        ),
    ]
    random.shuffle(buttons)

    builder = InlineKeyboardBuilder()
    for button in buttons:
        builder.row(button)

    return builder.as_markup(), confirm_phrase