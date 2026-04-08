from aiogram import Bot

from src.settings import settings


async def notify_admin(bot: Bot, context: str, error: Exception) -> None:
    """Send error notification to the admin."""

    text = (f"🚨 Error in {context}\n\n"
            f"Type: {type(error).__name__}\n"
            f"Details: {str(error)[:500]}")

    try:
        await bot.send_message(chat_id=settings.admin_telegram_id, text=text)
    except Exception:
        pass