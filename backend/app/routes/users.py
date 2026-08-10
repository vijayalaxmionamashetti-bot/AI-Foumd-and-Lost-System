from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from app.database import users_collection, items_collection
from app.schemas.user import UserData, UserUpdate
from app.schemas.item import ItemResponse
from app.utils.helpers import validate_object_id, serialize_doc

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.get(
    "/{user_id}",
    response_model=UserData,
    summary="Get user profile",
    description="Returns user information without password."
)
async def get_user(user_id: str):
    obj_id = validate_object_id(user_id)
    user = users_collection.find_one({"_id": obj_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    serialized = serialize_doc(user)
    return UserData(
        id=serialized["id"],
        name=serialized["name"],
        email=serialized["email"],
        role=serialized.get("role", "student"),
        created_at=serialized.get("created_at")
    )

@router.put(
    "/{user_id}",
    response_model=UserData,
    summary="Update user profile",
    description="Updates user name and/or email."
)
async def update_user(user_id: str, update_data: UserUpdate):
    obj_id = validate_object_id(user_id)
    user = users_collection.find_one({"_id": obj_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    update_dict = {}
    if update_data.name is not None:
        update_dict["name"] = update_data.name.strip()
    if update_data.email is not None:
        new_email = update_data.email.lower().strip()
        # Check if email taken by another user
        existing = users_collection.find_one({"email": new_email, "_id": {"$ne": obj_id}})
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already in use by another user"
            )
        update_dict["email"] = new_email
        
    if update_dict:
        users_collection.update_one({"_id": obj_id}, {"$set": update_dict})
        user = users_collection.find_one({"_id": obj_id})
        
    serialized = serialize_doc(user)
    return UserData(
        id=serialized["id"],
        name=serialized["name"],
        email=serialized["email"],
        role=serialized.get("role", "student"),
        created_at=serialized.get("created_at")
    )

@router.delete(
    "/{user_id}",
    summary="Delete user",
    description="Deletes user account."
)
async def delete_user(user_id: str):
    obj_id = validate_object_id(user_id)
    result = users_collection.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return {"message": "User deleted successfully"}

@router.get(
    "/{user_id}/items",
    response_model=List[ItemResponse],
    summary="Get items reported by user",
    description="Returns all items reported by a specific user with optional type and status filtering."
)
async def get_user_items(
    user_id: str,
    type: Optional[str] = Query(None, description="Filter by type: lost or found"),
    status: Optional[str] = Query(None, description="Filter by status: active, claimed, etc.")
):
    obj_id = validate_object_id(user_id)
    
    # Check user existence
    user = users_collection.find_one({"_id": obj_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
        
    query = {"user_id": obj_id}
    if type:
        query["type"] = type.lower()
    if status:
        query["status"] = status.lower()
        
    cursor = items_collection.find(query).sort("created_at", -1)
    items = [serialize_doc(doc) for doc in cursor]
    return items
