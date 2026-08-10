from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserCreate(BaseModel):
    name: str = Field(..., example="Vijay")
    email: EmailStr = Field(..., example="vijay@example.com")
    password: str = Field(..., example="123456")

class UserLogin(BaseModel):
    email: EmailStr = Field(..., example="vijay@example.com")
    password: str = Field(..., example="123456")

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, example="Vijay")
    email: Optional[EmailStr] = Field(None, example="vijay@example.com")

class UserInfo(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: str = "student"

class UserResponse(BaseModel):
    message: str
    user: UserInfo
