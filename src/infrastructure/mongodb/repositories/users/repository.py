from src.infrastructure.mongodb.client import MongoClient


class UserRepository:
    """User (students) database repository."""

    def __init__(self, client: MongoClient):
        """Initializing User repository."""
        if not client:
            raise ValueError("MongoDB client is required")
        self.collection = client.users()

    async def get_by_telegram_id(self, telegram_id: int) -> dict | None:
        """Getting the user by Telegram ID."""

        doc = await self.collection.find_one({"telegram_id": telegram_id})
        # Moving user ID field from _id to id
        if doc:
            doc["id"] = str(doc.pop("_id"))

        return doc

    async def update_by_emis_login_hash(self, emis_login_hash: str, data: dict) -> bool:
        """Updating user data by hash of EMIS login."""

        result = await self.collection.update_one(
            {"emis_login_hash": emis_login_hash}, {"$set": data}
        )

        # kinda is_updated
        return result.modified_count > 0

    async def delete_by_telegram_id(self, telegram_id: int) -> bool:
        """Deleting the user by Telegram ID."""

        result = await self.collection.delete_one({"telegram_id": telegram_id})

        return result.deleted_count > 0

    async def create(self, data: dict) -> str:
        """Creating the user."""

        result = await self.collection.insert_one(data)

        return str(result.inserted_id)
