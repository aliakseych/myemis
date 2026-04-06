from aiogram.fsm.storage.redis import RedisStorage

from src.bot.handlers import *
from src.infrastructure.emis.client import EMISClient
from src.infrastructure.mongodb.client import MongoClient
from src.infrastructure.mongodb.repositories.users.repository import UserRepository
from src.infrastructure.vault.client import VaultClient
from src.services.user import UserService
from src.settings import Settings

from aiogram import Bot, Dispatcher
from redis.asyncio import Redis


async def main(settings: Settings, vault_verify_ssl: str):
    """Starting main process of notifier of marks"""
    # Interfaces
    hc_vault = VaultClient(
        url=settings.hc_vault_url,
        token=settings.hc_vault_root_token,
        verify_ssl=vault_verify_ssl
    )
    print("Connected to Hashicorp Vault")
    emis_client = EMISClient(request_delay=0, concurrency=20)
    print("Connected to EMIS")
    mongo_client = MongoClient(uri=settings.mongo_uri, db_name=settings.mongo_db_name)
    print("Connected to Mongo")
    redis = Redis(
        host=settings.redis_host, password=settings.redis_password,
        socket_connect_timeout=2,
        decode_responses=True,
    )
    # Checking Redis connection
    await redis.ping()
    print("Connected to Redis")
    user_repository = UserRepository(client=mongo_client)

    # Services
    user_service = UserService(
        repository=user_repository, emis_client=emis_client, vault_client=hc_vault
    )

    # Telegram BotAPI stuff
    storage = RedisStorage(redis=redis)
    dispatcher = Dispatcher(storage=storage)
    bot = Bot(token=settings.telegram_botapi_token)

    # Registering handlers
    dispatcher.include_router(router=common_router_init())
    dispatcher.include_router(router=users_router_init())
    dispatcher.include_router(router=registration_router_init())

    try:
        print("Starting polling!")
        await dispatcher.start_polling(
            bot,
            user_service=user_service
        )
    finally:
        # Graceful stop
        await bot.close()
        # Closing aiohttp session
        await emis_client.session.close()
