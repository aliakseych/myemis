from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis

from src.bot.handlers import *
from src.infrastructure.emis.client import EMISClient
from src.infrastructure.mongodb.client import MongoClient
from src.infrastructure.mongodb.repositories.users.repository import UserRepository
from src.infrastructure.vault.client import VaultClient
from src.services.user import UserService
from src.settings import Settings


async def main(settings: Settings, vault_cert: str, redis_cert: str):
    """Starting main process of notifier of marks"""

    # - - - VAULT - - -
    hc_vault = VaultClient(
        url=settings.hc_vault_url,
        role_id=settings.hc_vault_role_id,
        secret_id=settings.hc_vault_secret_id,
        verify_ssl=vault_cert,
    )
    print("Connected to Hashicorp Vault")

    # - - - REDIS (password from Vault, TLS) - - -
    redis_secret = hc_vault.get_secret(path="infrastructure/redis")

    redis = Redis(
        host=settings.redis_host,
        password=redis_secret.get("password"),
        ssl=True,
        ssl_ca_certs=redis_cert,
        ssl_cert_reqs="none",  # self-signed cert in dev
        socket_connect_timeout=2,
        decode_responses=True,
    )
    await redis.ping()
    print("Connected to Redis")

    # - - - OTHER INTERFACES - - -
    emis_client = EMISClient(request_delay=0, concurrency=20)
    print("Connected to EMIS")

    mongo_client = MongoClient(uri=settings.mongo_uri, db_name=settings.mongo_db_name)
    print("Connected to Mongo")

    user_repository = UserRepository(client=mongo_client)

    # - - - SERVICES - - -
    user_service = UserService(
        repository=user_repository, emis_client=emis_client, vault_client=hc_vault
    )

    # - - - BOT - - -
    storage = RedisStorage(redis=redis)
    dispatcher = Dispatcher(storage=storage)
    bot = Bot(token=settings.telegram_botapi_token)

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
        await emis_client.session.close()
