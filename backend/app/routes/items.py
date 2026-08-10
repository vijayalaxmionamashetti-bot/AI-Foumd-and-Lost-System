from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from bson import ObjectId

from app.database import items_collection, users_collection
from app.models.item import ItemType, ItemStatus
from app.schemas.item import ItemCreate, ItemUpdate, ItemStatusUpdate, ItemResponse
from app.utils.helpers import to_object_id, serialize_doc

router = APIRouter(prefix="/api/items", tags=["Items"])

@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create lost/found item report",
    description="Create a new lost or found item report with active status."
)
async def create_item(payload: ItemCreate):
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    # Validate type
    if payload.type not in [ItemType.LOST, ItemType.FOUND]:
        raise HTTPException(
            status_code=400,
            detail="Item type must be either 'lost' or 'found'"
        )

    # Validate user_id format
    user_obj_id = to_object_id(payload.user_id)
    if users_collection is not None:
        user_exists = users_collection.find_one({"_id": user_obj_id})
        if not user_exists:
            raise HTTPException(status_code=404, detail=f"User with ID '{payload.user_id}' not found")

    now = datetime.now(timezone.utc)
    item_doc = {
        "user_id": user_obj_id,
        "type": payload.type.value,
        "item_name": payload.item_name.strip(),
        "description": payload.description.strip(),
        "category": payload.category.strip() if payload.category else None,
        "subcategory": payload.subcategory.strip() if payload.subcategory else None,
        "color": payload.color.strip() if payload.color else None,
        "brand": payload.brand.strip() if payload.brand else None,
        "location": payload.location.strip(),
        "date": payload.date.strip(),
        "image_url": payload.image_url,
        "status": ItemStatus.ACTIVE.value,
        "ai_analysis": None,
        "created_at": now,
        "updated_at": now
    }

    result = items_collection.insert_one(item_doc)
    item_doc["_id"] = result.inserted_id
    return ItemResponse(**serialize_doc(item_doc))

@router.get(
    "",
    response_model=List[ItemResponse],
    summary="Get list of items",
    description="Retrieve items with optional filters: type, status, category, location, and search text."
)
async def get_items(
    type: Optional[str] = Query(None, description="Filter by item type ('lost' or 'found')"),
    status: Optional[str] = Query(None, description="Filter by status ('active', 'closed', etc.)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    location: Optional[str] = Query(None, description="Filter by location"),
    search: Optional[str] = Query(None, description="Search term matching item name or description")
):
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    query = {}
    if type:
        query["type"] = type.lower()
    if status:
        query["status"] = status.lower()
    if category:
        query["category"] = {"$regex": category, "$options": "i"}
    if location:
        query["location"] = {"$regex": location, "$options": "i"}
    if search:
        query["$or"] = [
            {"item_name": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]

    cursor = items_collection.find(query).sort("created_at", -1)
    return [ItemResponse(**serialize_doc(doc)) for doc in cursor]

@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Get single item by ID",
    description="Retrieve item details by item_id."
)
async def get_item(item_id: str):
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(item_id)
    doc = items_collection.find_one({"_id": obj_id})
    if not doc:
        raise HTTPException(status_code=404, detail=f"Item with ID '{item_id}' not found")

    return ItemResponse(**serialize_doc(doc))

@router.put(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Update item",
    description="Update item attributes and set updated_at timestamp."
)
async def update_item(item_id: str, payload: ItemUpdate):
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(item_id)
    item = items_collection.find_one({"_id": obj_id})
    if not item:
        raise HTTPException(status_code=404, detail=f"Item with ID '{item_id}' not found")

    update_data = payload.dict(exclude_unset=True)
    if not update_data:
        return ItemResponse(**serialize_doc(item))

    # Convert enum to str if status is provided
    if "status" in update_data and hasattr(update_data["status"], "value"):
        update_data["status"] = update_data["status"].value

    update_data["updated_at"] = datetime.now(timezone.utc)

    items_collection.update_one({"_id": obj_id}, {"$set": update_data})
    updated_doc = items_collection.find_one({"_id": obj_id})
    return ItemResponse(**serialize_doc(updated_doc))

@router.delete(
    "/{item_id}",
    summary="Delete item",
    description="Delete item report by item_id."
)
async def delete_item(item_id: str):
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(item_id)
    result = items_collection.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail=f"Item with ID '{item_id}' not found")

    return {"message": "Item deleted successfully"}

@router.patch(
    "/{item_id}/status",
    response_model=ItemResponse,
    summary="Update item status",
    description="Change item status (active, possible_match, claimed, returned, closed)."
)
async def update_item_status(item_id: str, payload: ItemStatusUpdate):
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(item_id)
    item = items_collection.find_one({"_id": obj_id})
    if not item:
        raise HTTPException(status_code=404, detail=f"Item with ID '{item_id}' not found")

    new_status = payload.status.value
    now = datetime.now(timezone.utc)

    items_collection.update_one(
        {"_id": obj_id},
        {"$set": {"status": new_status, "updated_at": now}}
    )
    updated_doc = items_collection.find_one({"_id": obj_id})
    return ItemResponse(**serialize_doc(updated_doc))
