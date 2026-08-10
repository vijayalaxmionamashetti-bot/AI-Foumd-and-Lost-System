from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.database import users_collection
from app.models.user import UserRole
from app.schemas.user import UserCreate, UserLogin, RegisterResponse, LoginResponse, UserResponse
from app.utils.helpers import serialize_doc

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Registers a new user with plain-text password storage (prototype requirement)."
)
async def register_user(payload: UserCreate):
    if users_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    # Normalize email
    email = payload.email.lower().strip()

    # Check if user already exists
    existing_user = users_collection.find_one({"email": email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )

    user_doc = {
        "name": payload.name.strip(),
        "email": email,
        "password": payload.password,  # Stored unhashed per explicit prompt requirement
        "role": UserRole.STUDENT.value,
        "created_at": datetime.now(timezone.utc)
    }

    try:
        result = users_collection.insert_one(user_doc)
        user_doc["_id"] = result.inserted_id
        serialized = serialize_doc(user_doc)
        
        return RegisterResponse(
            message="User registered successfully",
            user=UserResponse(**serialized)
        )
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Database operation failed")

@router.post(
    "/login",
    response_model=LoginResponse,
    summary="User login",
    description="Authenticate user with email and plain-text password."
)
async def login_user(payload: UserLogin):
    if users_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    email = payload.email.lower().strip()
    user = users_collection.find_one({"email": email})

    if not user or user.get("password") != payload.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    serialized = serialize_doc(user)
    return LoginResponse(
        message="Login successful",
        user=UserResponse(**serialized)
    )
