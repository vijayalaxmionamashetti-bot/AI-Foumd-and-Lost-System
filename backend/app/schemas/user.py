from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.models.user import UserRole

class UserCreate(BaseModel):
    name: str = Field(..., example="Vijay")
    email: EmailStr = Field(..., example="vijay@example.com")
    password: str = Field(..., example="123456")

class UserLogin(BaseModel):
    email: EmailStr = Field(..., example="vijay@example.com")
    password: str = Field(..., example="123456")

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, example="Vijay Updated")
    email: Optional[EmailStr] = Field(None, example="vijay_updated@example.com")

class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str = UserRole.STUDENT.value
    created_at: Optional[datetime] = None

class RegisterResponse(BaseModel):
    message: str
    user: UserResponse

class LoginResponse(BaseModel):
    message: str
    user: UserResponse
