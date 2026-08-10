from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    name: str = Field(..., example="Vijay")
    email: EmailStr = Field(..., example="vijay@example.com")
    password: str = Field(..., min_length=1, example="123456")

class UserLogin(BaseModel):
    email: EmailStr = Field(..., example="vijay@example.com")
    password: str = Field(..., example="123456")

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, example="Vijay Updated")
    email: Optional[EmailStr] = Field(None, example="vijay_updated@example.com")

class UserData(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: str = "student"
    created_at: Optional[str] = None

class UserRegisterResponse(BaseModel):
    message: str = "User registered successfully"
    user: UserData

class UserLoginResponse(BaseModel):
    message: str = "Login successful"
    user: UserData
