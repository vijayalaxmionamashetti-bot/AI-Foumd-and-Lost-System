from bson import ObjectId
from datetime import datetime
from fastapi import HTTPException

def validate_object_id(id_str: str) -> ObjectId:
    """Validate and convert string to PyMongo ObjectId. Raise HTTP 400 if invalid."""
    if not id_str or not ObjectId.is_valid(id_str):
        raise HTTPException(status_code=400, detail="Invalid ObjectId format")
    return ObjectId(id_str)

def serialize_doc(doc: dict) -> dict:
    """Convert PyMongo document ObjectId and Datetime fields into serializable formats."""
    if not doc:
        return doc
    
    serialized = {}
    for key, value in doc.items():
        if key == "_id":
            serialized["id"] = str(value)
            serialized["_id"] = str(value)
        elif isinstance(value, ObjectId):
            serialized[key] = str(value)
        elif isinstance(value, datetime):
            serialized[key] = value.isoformat()
        elif isinstance(value, dict):
            serialized[key] = serialize_doc(value)
        elif isinstance(value, list):
            serialized[key] = [
                serialize_doc(v) if isinstance(v, dict) else (str(v) if isinstance(v, ObjectId) else v)
                for v in value
            ]
        else:
            serialized[key] = value
    return serialized
