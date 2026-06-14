"""
MongoDB helper module for saving and retrieving SMS scan history.
"""
from datetime import datetime
from django.conf import settings
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

try:
    client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=2000)
    # Test connection
    client.admin.command('ping')
    db = client[settings.MONGODB_DB]
    scans_collection = db.scans
    users_collection = db.users
    MONGO_CONNECTED = True
except Exception as e:
    print(f"MongoDB connection error: {e}")
    scans_collection = None
    users_collection = None
    MONGO_CONNECTED = False


def save_scan(sms_text, verdict, score, red_flags, api_scores):
    """Insert a scan result into the MongoDB scans collection."""
    if not MONGO_CONNECTED or scans_collection is None:
        print("Warning: MongoDB not connected, scan not saved.")
        return
    
    try:
        scans_collection.insert_one(
            {
                'sms_text': sms_text,
                'verdict': verdict,
                'score': score,
                'red_flags': red_flags,
                'api_scores': api_scores,
                'created_at': datetime.utcnow(),
            }
        )
    except Exception as e:
        print(f"Error saving scan: {e}")


def get_recent_scans(limit=10):
    """Return the most recent scans sorted by created_at descending."""
    if not MONGO_CONNECTED or scans_collection is None:
        return []
    
    try:
        cursor = scans_collection.find({}, {'_id': False}).sort('created_at', -1).limit(limit)
        return list(cursor)
    except Exception as e:
        print(f"Error retrieving scans: {e}")
        return []


def save_user(username, password):
    """Register a new user."""
    if not MONGO_CONNECTED or users_collection is None:
        return False, "Database not connected"
    
    try:
        # Check if user exists
        if users_collection.find_one({'username': username}):
            return False, "User already exists"
        
        users_collection.insert_one({
            'username': username,
            'password': password,
            'created_at': datetime.utcnow(),
        })
        return True, "User registered successfully"
    except Exception as e:
        return False, f"Error registering user: {e}"


def verify_user(username, password):
    """Verify user credentials."""
    if not MONGO_CONNECTED or users_collection is None:
        return False
    
    try:
        user = users_collection.find_one({'username': username, 'password': password})
        return user is not None
    except Exception as e:
        print(f"Error verifying user: {e}")
        return False
