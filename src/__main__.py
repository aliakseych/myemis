import argparse
import asyncio
from src.notifier import main as notifier_main
from src.bot import main as bot_main

from src.settings import settings

parser = argparse.ArgumentParser(description="MyEMIS services launcher")
parser.add_argument(
    "service",
    help="Service: either bot or notifier",
)
parser.add_argument(
    "--vault_cert", "-c",
    help="Vault certificate path",
)
args = parser.parse_args()

if args.service == "bot":
    asyncio.run(bot_main.main(settings, args.vault_cert))
elif args.service == "notifier":
    asyncio.run(notifier_main.main(settings, args.vault_cert))