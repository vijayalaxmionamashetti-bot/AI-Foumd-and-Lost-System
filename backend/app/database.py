import sys
import logging
from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, PyMongoError
from app.config import settings

logger = logging.getLogger("uvicorn.error")

try:
    if not settings.MONGODB_URI:
        logger.warning("MONGODB_URI is not set in environment variables.")
    
    client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
    db = client[settings.MONGODB_DATABASE]
    
    # Collections
    users_collection = db["users"]
    items_collection = db["items"]
    matches_collection = db["matches"]

except Exception as e:
    logger.error(f"Failed to initialize MongoDB client: {e}")
    client = None
    db = None
    users_collection = None
    items_collection = None
    matches_collection = None

def init_db_indexes():
    """Verify connection and create required database indexes."""
    if client is None or db is None:
        logger.error("MongoDB client is not initialized.")
        return False

    try:
        # Verify connection with ping
        client.admin.command('ping')
        logger.info("Successfully connected to MongoDB Atlas!")
        
        # Create indexes
        users_collection.create_index([("email", ASCENDING)], unique=True)
        
        items_collection.create_index([("user_id", ASCENDING)])
        items_collection.create_index([("type", ASCENDING)])
        items_collection.create_index([("status", ASCENDING)])
        items_collection.create_index([("category", ASCENDING)])
        items_collection.create_index([("location", ASCENDING)])
        
        matches_collection.create_index([("lost_item_id", ASCENDING)])
        matches_collection.create_index([("found_item_id", ASCENDING)])
        
        logger.info("MongoDB indexes created successfully.")
        return True
    except ConnectionFailure as cf:
        logger.error(f"MongoDB Atlas connection ping failed: {cf}")
        return False
    except PyMongoError as pme:
        logger.error(f"MongoDB index creation failed: {pme}")
        return False
    except Exception as ex:
        logger.error(f"Unexpected error initializing database: {ex}")
        return False

def get_db():
    """Dependency getter for DB instance."""
    return db
