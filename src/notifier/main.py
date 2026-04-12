import asyncio

from aiogram import Bot

from src.bot.utils.mark_notifications import build_mark_notifications
from src.domain.user import User
from src.infrastructure.emis.client import EMISClient
from src.infrastructure.mongodb.client import MongoClient
from src.infrastructure.mongodb.repositories.users.repository import UserRepository
from src.infrastructure.vault.client import VaultClient
from src.services.user import UserService
from src.settings import Settings

# Max users processed simultaneously.
# Caps concurrent Vault reads, DB writes, and Telegram sends.
# EMIS HTTP concurrency is controlled separately by EMISClient's own semaphore.
_USER_CONCURRENCY = 10


async def _process_user(
        user: User,
        user_service: UserService,
        bot: Bot,
        semaphore: asyncio.Semaphore
) -> None:
    async with semaphore:
        new_marks = await user_service.get_new_marks_for_user(user)
        texts = build_mark_notifications(user, new_marks)
        print(user.id)
        for text in texts:
            await bot.send_message(chat_id=user.telegram_id, text=text)


async def main(settings: Settings, vault_cert: str):
    """Scan all users, fetch new marks, and send notifications."""

    hc_vault = VaultClient(
        url=settings.hc_vault_url,
        role_id=settings.hc_vault_notifier_role_id,
        secret_id=settings.hc_vault_notifier_secret_id,
        verify_ssl=vault_cert,
    )
    emis_client = EMISClient(concurrency=20)
    mongo_client = MongoClient(uri=settings.mongo_uri, db_name=settings.mongo_db_name)
    bot = Bot(token=settings.telegram_botapi_token)

    repository = UserRepository(client=mongo_client)
    user_service = UserService(
        repository=repository, emis_client=emis_client, vault_client=hc_vault
    )

    users = [User(**u) for u in await repository.get_all()]

    semaphore = asyncio.Semaphore(_USER_CONCURRENCY)
    results = await asyncio.gather(
        *[_process_user(user, user_service, bot, semaphore) for user in users],
        return_exceptions=True
    )

    # Report per-user failures to admin without stopping the run
    for user, result in zip(users, results):
        if isinstance(result, Exception):
            try:
                await bot.send_message(
                    chat_id=settings.admin_telegram_id,
                    text=(f"🚨 Notifier failed for user {user.telegram_id}\n\n"
                          f"Type: {type(result).__name__}\n"
                          f"Details: {str(result)[:500]}")
                )
            except Exception:
                pass

    await bot.session.close()
    await emis_client.session.close()