from aiogram.filters import Filter
from aiogram.types import TelegramObject

from src.services.user import UserService


class IsUser(Filter):
    """Filter to check if user is user."""

    def __init__(self, is_user: bool) -> None:
        """Initialize filter."""
        self.is_user = is_user

    async def __call__(self, event: TelegramObject, user_service: UserService) -> bool:
        """Handle call of Telegram event."""
        user = await user_service.get_user_by_telegram_id(
            telegram_id=event.from_user.id)

        is_user = False
        if user is not None:
            is_user = True

        return is_user is self.is_user
