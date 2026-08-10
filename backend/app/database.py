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
    logger.error(f"Error initializing MongoDB client: {e}")
    client = None
    db = None
    users_collection = None
    items_collection = None
    matches_collection = None

def init_db():
    """Verify database connection and initialize collection indexes."""
    if client is None:
        raise RuntimeError("MongoDB client is not initialized")
    try:
        # Ping the server to verify connection
        client.admin.command('ping')
        logger.info(f"Successfully connected to MongoDB Atlas database: {settings.MONGODB_DATABASE}")
        
        # Create indexes
        users_collection.create_index([("email", ASCENDING)], unique=True)
        items_collection.create_index([("user_id", ASCENDING)])
        items_collection.create_index([("type", ASCENDING)])
        items_collection.create_index([("status", ASCENDING)])
        items_collection.create_index([("category", ASCENDING)])
        items_collection.create_index([("location", ASCENDING)])
        matches_collection.create_index([("lost_item_id", ASCENDING)])
        matches_collection.create_index([("found_item_id", ASCENDING)])
        
        logger.info("Database indexes ensured successfully.")
        return True
    except ConnectionFailure as cf:
        logger.error(f"MongoDB connection failure: {cf}")
        raise RuntimeError(f"Could not connect to MongoDB Atlas: {cf}")
    except PyMongoError as pe:
        logger.error(f"MongoDB error during init: {pe}")
        raise RuntimeError(f"MongoDB initialization error: {pe}")
