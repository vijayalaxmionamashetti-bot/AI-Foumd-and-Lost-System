from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pymongo.errors import DuplicateKeyError

from app.database import users_collection, items_collection
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.item import ItemResponse
from app.utils.helpers import to_object_id, serialize_doc

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve user profile by user_id without exposing password."
)
async def get_user(user_id: str):
    if users_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(user_id)
    user = users_collection.find_one({"_id": obj_id})

    if not user:
        raise HTTPException(status_code=404, detail=f"User with ID '{user_id}' not found")

    return UserResponse(**serialize_doc(user))

@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user details",
    description="Update user name and/or email."
)
async def update_user(user_id: str, payload: UserUpdate):
    if users_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(user_id)
    user = users_collection.find_one({"_id": obj_id})
    if not user:
        raise HTTPException(status_code=404, detail=f"User with ID '{user_id}' not found")

    update_fields = {}
    if payload.name is not None:
        update_fields["name"] = payload.name.strip()
    if payload.email is not None:
        new_email = payload.email.lower().strip()
        if new_email != user.get("email"):
            existing = users_collection.find_one({"email": new_email})
            if existing:
                raise HTTPException(status_code=409, detail="Email address is already in use")
            update_fields["email"] = new_email

    if not update_fields:
        return UserResponse(**serialize_doc(user))

    try:
        users_collection.update_one({"_id": obj_id}, {"$set": update_fields})
        updated_user = users_collection.find_one({"_id": obj_id})
        return UserResponse(**serialize_doc(updated_user))
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Email address is already in use")

@router.delete(
    "/{user_id}",
    summary="Delete user",
    description="Delete user profile by ID."
)
async def delete_user(user_id: str):
    if users_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(user_id)
    result = users_collection.delete_one({"_id": obj_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail=f"User with ID '{user_id}' not found")

    return {"message": "User deleted successfully"}

@router.get(
    "/{user_id}/items",
    response_model=List[ItemResponse],
    summary="Get user's reported items",
    description="Retrieve all items reported by a specific user with optional type and status filtering."
)
async def get_user_items(
    user_id: str,
    type: Optional[str] = Query(None, description="Filter by type ('lost' or 'found')"),
    status: Optional[str] = Query(None, description="Filter by status ('active', 'claimed', etc.)")
):
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    # Verify user exists
    obj_id = to_object_id(user_id)
    if not users_collection.find_one({"_id": obj_id}):
        raise HTTPException(status_code=404, detail=f"User with ID '{user_id}' not found")

    # Allow string or ObjectId matching for user_id in items collection
    query = {"$or": [{"user_id": obj_id}, {"user_id": user_id}]}
    if type:
        query["type"] = type.lower()
    if status:
        query["status"] = status.lower()

    cursor = items_collection.find(query).sort("created_at", -1)
    return [ItemResponse(**serialize_doc(doc)) for doc in cursor]
