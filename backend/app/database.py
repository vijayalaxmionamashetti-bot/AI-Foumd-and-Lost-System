import logging
from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, PyMongoError
from app.config import settings

logger = logging.getLogger("uvicorn.error")

try:
    if not settings.MONGODB_URI:
        logger.warning("MONGODB_URI is not set in environment variables.")
    
    client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
    # Ping the server to test connection
    client.admin.command('ping')
    logger.info("Successfully connected to MongoDB Atlas!")
    
    db = client[settings.MONGODB_DATABASE]
    users_collection = db["users"]
    items_collection = db["items"]
    matches_collection = db["matches"]

    def create_indexes():
        try:
            # Users indexes
            users_collection.create_index([("email", ASCENDING)], unique=True)

            # Items indexes
            items_collection.create_index([("user_id", ASCENDING)])
            items_collection.create_index([("type", ASCENDING)])
            items_collection.create_index([("status", ASCENDING)])
            items_collection.create_index([("category", ASCENDING)])
            items_collection.create_index([("location", ASCENDING)])

            # Matches indexes
            matches_collection.create_index([("lost_item_id", ASCENDING)])
            matches_collection.create_index([("found_item_id", ASCENDING)])
            
            logger.info("MongoDB indexes created successfully.")
        except Exception as e:
            logger.error(f"Error creating MongoDB indexes: {e}")

    create_indexes()

except (ConnectionFailure, PyMongoError, Exception) as e:
    logger.error(f"Failed to connect to MongoDB Atlas: {e}")
    client = None
    db = None
    users_collection = None
    items_collection = None
    matches_collection = None

def get_database():
    return db
