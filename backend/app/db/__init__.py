"""
MongoDB database connection and helpers
"""

from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import logging

logger = logging.getLogger(__name__)

# Global database instance
db = None
client = None


def connect_to_mongo(mongo_url: str, db_name: str):
    """Create MongoDB connection"""
    global db, client
    try:
        client = MongoClient(mongo_url, server_api=ServerApi("1"))
        # Test connection
        client.admin.command("ping")
        db = client[db_name]
        logger.info(f"Connected to MongoDB: {db_name}")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


def close_mongo_connection():
    """Close MongoDB connection"""
    global client
    if client:
        client.close()
        logger.info("Closed MongoDB connection")


def get_db() -> object:
    """Get database instance"""
    if db is None:
        raise RuntimeError("Database not initialized. Call connect_to_mongo first.")
    return db
