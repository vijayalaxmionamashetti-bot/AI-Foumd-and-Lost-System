from fastapi import APIRouter, HTTPException, status
from app.database import users_collection
from app.models.user import create_user_doc
from app.schemas.user import UserCreate, UserLogin, UserRegisterResponse, UserLoginResponse, UserData
from app.utils.helpers import serialize_doc

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post(
    "/register",
    response_model=UserRegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Registers a new user with name, email, and plain text password. Returns user info without password."
)
async def register_user(user_data: UserCreate):
    email = user_data.email.lower().strip()
    
    # Check if user already exists
    existing_user = users_collection.find_one({"email": email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )
    
    # Create user document (Plain-text password per explicit requirements)
    user_doc = create_user_doc(
        name=user_data.name.strip(),
        email=email,
        password=user_data.password,
        role="student"
    )
    
    result = users_collection.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    serialized = serialize_doc(user_doc)
    
    return UserRegisterResponse(
        message="User registered successfully",
        user=UserData(
            id=serialized["id"],
            name=serialized["name"],
            email=serialized["email"],
            role=serialized.get("role", "student"),
            created_at=serialized.get("created_at")
        )
    )

@router.post(
    "/login",
    response_model=UserLoginResponse,
    summary="User Login",
    description="Authenticates user using email and plain-text password."
)
async def login_user(credentials: UserLogin):
    email = credentials.email.lower().strip()
    
    user = users_collection.find_one({"email": email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Direct plain-text password comparison per explicit requirement
    if user.get("password") != credentials.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    serialized = serialize_doc(user)
    
    return UserLoginResponse(
        message="Login successful",
        user=UserData(
            id=serialized["id"],
            name=serialized["name"],
            email=serialized["email"],
            role=serialized.get("role", "student"),
            created_at=serialized.get("created_at")
        )
    )
