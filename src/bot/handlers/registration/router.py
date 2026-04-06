from aiogram import Router

from src.bot.filters.is_user import IsUser

router = Router()

def initialize_router() -> Router:
    """Initializing filters and other stuff."""

    router.message.filter(IsUser(is_user=False))
    router.callback_query.filter(IsUser(is_user=False))

    return router
