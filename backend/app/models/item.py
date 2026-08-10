from datetime import datetime
from typing import Optional, Dict, Any
from bson import ObjectId

def create_item_doc(
    user_id: ObjectId,
    type: str,
    item_name: str,
    description: str,
    location: str,
    date: str,
    category: Optional[str] = None,
    subcategory: Optional[str] = None,
    color: Optional[str] = None,
    brand: Optional[str] = None,
    image_url: Optional[str] = None,
    status: str = "active",
    ai_analysis: Optional[Dict[str, Any]] = None
) -> dict:
    now = datetime.utcnow()
    return {
        "user_id": user_id,
        "type": type,
        "item_name": item_name,
        "description": description,
        "category": category,
        "subcategory": subcategory,
        "color": color,
        "brand": brand,
        "location": location,
        "date": date,
        "image_url": image_url,
        "status": status,
        "ai_analysis": ai_analysis,
        "created_at": now,
        "updated_at": now
    }
