from motor.motor_asyncio import AsyncIOMotorClient


class MongoClient:
    """MongoDB client."""

    def __init__(self, uri: str, db_name: str):
        """Initializing mongodb session."""

        # Params check
        if not all([uri, db_name]):
            raise ValueError("uri and db_name are required")

        self.client = AsyncIOMotorClient(uri)
        self.db = self.client[db_name]

        # if not self.client.is_mongos:
        #     raise Exception("Can't connect to mongodb!")

    def users(self):
        """Getting users collection."""
        return self.db["users"]
