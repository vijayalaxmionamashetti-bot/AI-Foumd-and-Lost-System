from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime
import re
from app.database import items_collection
from app.schemas.item import ItemCreate, ItemUpdate, ItemStatusUpdate, ItemResponse
from app.models.item import create_item_doc
from app.utils.helpers import parse_object_id, serialize_doc

router = APIRouter(prefix="/api/items", tags=["Items"])

ALLOWED_TYPES = {"lost", "found"}
ALLOWED_STATUSES = {"active", "possible_match", "claimed", "returned", "closed"}

@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a lost or found item report",
    description="Creates a new item report. Automatically sets status to 'active' and sets timestamps."
)
async def create_item(item_in: ItemCreate):
    if items_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    if item_in.type.lower() not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Item type must be either 'lost' or 'found'"
        )

    user_obj_id = parse_object_id(item_in.user_id)

    item_doc = create_item_doc(
        user_id=user_obj_id,
        type=item_in.type.lower(),
        item_name=item_in.item_name,
        description=item_in.description,
        location=item_in.location,
        date=item_in.date,
        category=item_in.category,
        subcategory=item_in.subcategory,
        color=item_in.color,
        brand=item_in.brand,
        image_url=item_in.image_url,
        status="active"
    )

    result = items_collection.insert_one(item_doc)
    item_doc["_id"] = result.inserted_id

    return serialize_doc(item_doc)

@router.get(
    "",
    response_model=List[ItemResponse],
    summary="Get all items",
    description="Supports optional filtering by type, status, category, location, or search term."
)
async def get_items(
    type: Optional[str] = Query(None, description="Filter by 'lost' or 'found'"),
    status: Optional[str] = Query(None, description="Filter by status e.g. 'active'"),
    category: Optional[str] = Query(None, description="Filter by category"),
    location: Optional[str] = Query(None, description="Filter by location"),
    search: Optional[str] = Query(None, description="Search term for item name or description")
):
    if items_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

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
        regex = re.compile(re.escape(search), re.IGNORECASE)
        query["$or"] = [
            {"item_name": regex},
            {"description": regex},
            {"category": regex},
            {"brand": regex}
        ]

    cursor = items_collection.find(query).sort("created_at", -1)
    return [serialize_doc(doc) for doc in cursor]

@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Get single item",
    description="Returns details for a single item by ID."
)
async def get_item(item_id: str):
    obj_id = parse_object_id(item_id)
    if items_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    item = items_collection.find_one({"_id": obj_id})
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    return serialize_doc(item)

@router.put(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Update item",
    description="Allows updating item metadata. Automatically updates updated_at timestamp."
)
async def update_item(item_id: str, item_in: ItemUpdate):
    obj_id = parse_object_id(item_id)
    if items_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    existing_item = items_collection.find_one({"_id": obj_id})
    if not existing_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    update_data = {k: v for k, v in item_in.dict(exclude_unset=True).items() if v is not None}
    
    if "status" in update_data and update_data["status"].lower() not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Allowed values: {', '.join(ALLOWED_STATUSES)}"
        )

    update_data["updated_at"] = datetime.utcnow()

    items_collection.update_one({"_id": obj_id}, {"$set": update_data})
    updated_item = items_collection.find_one({"_id": obj_id})
    return serialize_doc(updated_item)

@router.delete(
    "/{item_id}",
    summary="Delete item",
    description="Deletes an item record by ID."
)
async def delete_item(item_id: str):
    obj_id = parse_object_id(item_id)
    if items_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    result = items_collection.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    return {"message": "Item deleted successfully"}

@router.patch(
    "/{item_id}/status",
    response_model=ItemResponse,
    summary="Update item status",
    description="Updates only the status of an item."
)
async def update_item_status(item_id: str, status_in: ItemStatusUpdate):
    obj_id = parse_object_id(item_id)
    if items_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    new_status = status_in.status.lower()
    if new_status not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Allowed values: {', '.join(ALLOWED_STATUSES)}"
        )

    existing_item = items_collection.find_one({"_id": obj_id})
    if not existing_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    items_collection.update_one(
        {"_id": obj_id},
        {"$set": {"status": new_status, "updated_at": datetime.utcnow()}}
    )
    updated_item = items_collection.find_one({"_id": obj_id})
    return serialize_doc(updated_item)
