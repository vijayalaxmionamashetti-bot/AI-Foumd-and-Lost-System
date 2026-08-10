from bson import ObjectId
from fastapi import HTTPException, status
from datetime import datetime

def parse_object_id(id_str: str) -> ObjectId:
    """Validates and converts a string to a PyMongo ObjectId."""
    if not id_str or not isinstance(id_str, str) or not ObjectId.is_valid(id_str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid ObjectId format: '{id_str}'"
        )
    return ObjectId(id_str)

def serialize_doc(doc: dict) -> dict:
    """Converts MongoDB document to a JSON-serializable dictionary."""
    if not doc:
        return {}
    
    result = dict(doc)
    if "_id" in result:
        result["id"] = str(result.pop("_id"))
    
    # Convert ObjectIds to strings
    for key, value in result.items():
        if isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, datetime):
            result[key] = value.isoformat()
        elif isinstance(value, dict):
            result[key] = serialize_doc(value)
            
    return result
