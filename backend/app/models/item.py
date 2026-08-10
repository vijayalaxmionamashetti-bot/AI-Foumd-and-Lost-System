from datetime import datetime
from bson import ObjectId

def create_item_doc(
    user_id: ObjectId,
    item_type: str,
    item_name: str,
    description: str,
    location: str,
    date: str,
    category: str = None,
    subcategory: str = None,
    color: str = None,
    brand: str = None,
    image_url: str = None,
    status: str = "active",
    ai_analysis: dict = None
) -> dict:
    """Create a MongoDB item document dictionary."""
    now = datetime.utcnow()
    return {
        "user_id": user_id,
        "type": item_type,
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
