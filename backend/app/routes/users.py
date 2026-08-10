from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from app.database import users_collection, items_collection
from app.schemas.user import UserInfo, UserUpdate
from app.schemas.item import ItemResponse
from app.utils.helpers import parse_object_id, serialize_doc

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.get(
    "/{user_id}",
    response_model=UserInfo,
    summary="Get user by ID",
    description="Returns user information without password."
)
async def get_user(user_id: str):
    obj_id = parse_object_id(user_id)
    if users_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")
    
    user = users_collection.find_one({"_id": obj_id})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    serialized = serialize_doc(user)
    return UserInfo(
        id=serialized["id"],
        name=serialized["name"],
        email=serialized["email"],
        role=serialized.get("role", "student")
    )

@router.put(
    "/{user_id}",
    response_model=UserInfo,
    summary="Update user",
    description="Allows updating user name and email."
)
async def update_user(user_id: str, user_in: UserUpdate):
    obj_id = parse_object_id(user_id)
    if users_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    user = users_collection.find_one({"_id": obj_id})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    update_fields = {}
    if user_in.name is not None:
        update_fields["name"] = user_in.name
    if user_in.email is not None:
        existing_email = users_collection.find_one({
            "email": user_in.email.lower(),
            "_id": {"$ne": obj_id}
        })
        if existing_email:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use")
        update_fields["email"] = user_in.email.lower()

    if update_fields:
        users_collection.update_one({"_id": obj_id}, {"$set": update_fields})
        user = users_collection.find_one({"_id": obj_id})

    serialized = serialize_doc(user)
    return UserInfo(
        id=serialized["id"],
        name=serialized["name"],
        email=serialized["email"],
        role=serialized.get("role", "student")
    )

@router.delete(
    "/{user_id}",
    summary="Delete user",
    description="Deletes a user record by ID."
)
async def delete_user(user_id: str):
    obj_id = parse_object_id(user_id)
    if users_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    result = users_collection.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    return {"message": "User deleted successfully"}

@router.get(
    "/{user_id}/items",
    response_model=List[ItemResponse],
    summary="Get user items",
    description="Return all items reported by a specific user with optional type/status filters."
)
async def get_user_items(
    user_id: str,
    type: Optional[str] = Query(None, description="'lost' or 'found'"),
    status: Optional[str] = Query(None, description="'active', 'possible_match', etc.")
):
    obj_id = parse_object_id(user_id)
    if items_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    query = {"user_id": obj_id}
    if type:
        query["type"] = type
    if status:
        query["status"] = status

    cursor = items_collection.find(query).sort("created_at", -1)
    items = [serialize_doc(doc) for doc in cursor]
    return items
