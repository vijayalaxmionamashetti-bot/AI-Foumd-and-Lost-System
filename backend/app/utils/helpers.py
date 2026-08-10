from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException

def to_object_id(id_str: str) -> ObjectId:
    """Validate string and convert to BSON ObjectId, or raise HTTP 400."""
    try:
        return ObjectId(id_str)
    except (InvalidId, TypeError, ValueError):
        raise HTTPException(status_code=400, detail=f"Invalid ObjectId format: '{id_str}'")

def serialize_doc(doc: dict) -> dict:
    """Convert MongoDB document ObjectId fields to string for JSON serialization."""
    if not doc:
        return doc
    
    cleaned = dict(doc)
    if "_id" in cleaned:
        cleaned["id"] = str(cleaned.pop("_id"))
    
    # Convert known ObjectId fields to string if present
    for key in ["user_id", "lost_item_id", "found_item_id"]:
        if key in cleaned and isinstance(cleaned[key], ObjectId):
            cleaned[key] = str(cleaned[key])
            
    return cleaned
