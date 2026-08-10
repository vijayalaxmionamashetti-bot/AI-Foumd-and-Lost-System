from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime
from app.database import items_collection, users_collection
from app.models.item import create_item_doc
from app.schemas.item import ItemCreate, ItemUpdate, ItemStatusUpdate, ItemResponse
from app.utils.helpers import validate_object_id, serialize_doc

router = APIRouter(prefix="/api/items", tags=["Items"])

ALLOWED_TYPES = {"lost", "found"}
ALLOWED_STATUSES = {"active", "possible_match", "claimed", "returned", "closed"}

@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a lost or found item report",
    description="Creates a new item report. Automatically sets status to 'active'."
)
async def create_item(item_data: ItemCreate):
    item_type = item_data.type.lower().strip()
    if item_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid item type '{item_data.type}'. Must be 'lost' or 'found'."
        )
        
    user_obj_id = validate_object_id(item_data.user_id)
    # Check user existence
    user = users_collection.find_one({"_id": user_obj_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User specified by user_id not found"
        )
        
    item_doc = create_item_doc(
        user_id=user_obj_id,
        item_type=item_type,
        item_name=item_data.item_name.strip(),
        description=item_data.description.strip(),
        location=item_data.location.strip(),
        date=item_data.date.strip(),
        category=item_data.category.strip() if item_data.category else None,
        subcategory=item_data.subcategory.strip() if item_data.subcategory else None,
        color=item_data.color.strip() if item_data.color else None,
        brand=item_data.brand.strip() if item_data.brand else None,
        image_url=item_data.image_url,
        status="active"
    )
    
    result = items_collection.insert_one(item_doc)
    item_doc["_id"] = result.inserted_id
    return serialize_doc(item_doc)

@router.get(
    "",
    response_model=List[ItemResponse],
    summary="Get all items",
    description="Returns list of items with optional filters: type, status, category, location, and search text."
)
async def get_items(
    type: Optional[str] = Query(None, description="Filter by type: lost or found"),
    status: Optional[str] = Query(None, description="Filter by status: active, possible_match, claimed, returned, closed"),
    category: Optional[str] = Query(None, description="Filter by category"),
    location: Optional[str] = Query(None, description="Filter by location"),
    search: Optional[str] = Query(None, description="Search query in item_name or description")
):
    query = {}
    if type:
        query["type"] = type.lower().strip()
    if status:
        query["status"] = status.lower().strip()
    if category:
        query["category"] = {"$regex": category.strip(), "$options": "i"}
    if location:
        query["location"] = {"$regex": location.strip(), "$options": "i"}
    if search:
        search_regex = {"$regex": search.strip(), "$options": "i"}
        query["$or"] = [
            {"item_name": search_regex},
            {"description": search_regex}
        ]
        
    cursor = items_collection.find(query).sort("created_at", -1)
    items = [serialize_doc(doc) for doc in cursor]
    return items

@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Get single item",
    description="Returns detailed information for a specific item by ID."
)
async def get_item(item_id: str):
    obj_id = validate_object_id(item_id)
    item = items_collection.find_one({"_id": obj_id})
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    return serialize_doc(item)

@router.put(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Update item",
    description="Updates information of an existing item."
)
async def update_item(item_id: str, update_data: ItemUpdate):
    obj_id = validate_object_id(item_id)
    item = items_collection.find_one({"_id": obj_id})
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
        
    update_dict = {}
    for field, val in update_data.dict(exclude_unset=True).items():
        if val is not None:
            if field == "status" and val.lower() not in ALLOWED_STATUSES:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid status '{val}'. Allowed values: {list(ALLOWED_STATUSES)}"
                )
            update_dict[field] = val
            
    if update_dict:
        update_dict["updated_at"] = datetime.utcnow()
        items_collection.update_one({"_id": obj_id}, {"$set": update_dict})
        item = items_collection.find_one({"_id": obj_id})
        
    return serialize_doc(item)

@router.delete(
    "/{item_id}",
    summary="Delete item",
    description="Deletes an item report by ID."
)
async def delete_item(item_id: str):
    obj_id = validate_object_id(item_id)
    result = items_collection.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    return {"message": "Item deleted successfully"}

@router.patch(
    "/{item_id}/status",
    response_model=ItemResponse,
    summary="Update item status",
    description="Updates status of an item (e.g. active, possible_match, claimed, returned, closed)."
)
async def update_item_status(item_id: str, status_payload: ItemStatusUpdate):
    obj_id = validate_object_id(item_id)
    new_status = status_payload.status.lower().strip()
    if new_status not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status '{new_status}'. Allowed values: {list(ALLOWED_STATUSES)}"
        )
        
    item = items_collection.find_one({"_id": obj_id})
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
        
    now = datetime.utcnow()
    items_collection.update_one({"_id": obj_id}, {"$set": {"status": new_status, "updated_at": now}})
    updated_item = items_collection.find_one({"_id": obj_id})
    return serialize_doc(updated_item)
