from fastapi import APIRouter, HTTPException, status
from app.database import users_collection
from app.schemas.user import UserCreate, UserLogin, UserResponse, UserInfo
from app.models.user import create_user_doc
from app.utils.helpers import serialize_doc

router = APIRouter(prefix="/api/auth", tags=["Auth"])

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Registers a new user with email, name, and plain-text password. Default role is student."
)
async def register_user(user_in: UserCreate):
    if users_collection is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database operation failed"
        )
    
    # Check if user already exists
    existing_user = users_collection.find_one({"email": user_in.email.lower()})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Store user with plain text password (as specified in explicit constraints)
    user_doc = create_user_doc(
        name=user_in.name,
        email=user_in.email.lower(),
        password=user_in.password,
        role="student"
    )

    result = users_collection.insert_one(user_doc)
    created_id = str(result.inserted_id)

    return UserResponse(
        message="User registered successfully",
        user=UserInfo(
            id=created_id,
            name=user_in.name,
            email=user_in.email.lower(),
            role="student"
        )
    )

@router.post(
    "/login",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="User login",
    description="Authenticates user by direct plain-text password check."
)
async def login_user(credentials: UserLogin):
    if users_collection is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database operation failed"
        )

    user = users_collection.find_one({"email": credentials.email.lower()})
    if not user or user.get("password") != credentials.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    serialized = serialize_doc(user)
    return UserResponse(
        message="Login successful",
        user=UserInfo(
            id=serialized["id"],
            name=serialized["name"],
            email=serialized["email"],
            role=serialized.get("role", "student")
        )
    )
