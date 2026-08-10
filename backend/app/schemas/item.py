from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.models.item import ItemType, ItemStatus

class AIAnalysis(BaseModel):
    category: Optional[str] = None
    subcategory: Optional[str] = None
    color: Optional[str] = None
    brand: Optional[str] = None
    keywords: Optional[List[str]] = Field(default_factory=list)

class ItemCreate(BaseModel):
    user_id: str = Field(..., example="64d1f2a3b4c5d6e7f8a9b0c1")
    type: ItemType = Field(..., example="lost")
    item_name: str = Field(..., example="Black HP Laptop Bag")
    description: str = Field(..., example="Black laptop bag containing an HP charger")
    location: str = Field(..., example="College Library")
    date: str = Field(..., example="2026-08-10")
    category: Optional[str] = Field(None, example="electronics")
    subcategory: Optional[str] = Field(None, example="laptop bag")
    color: Optional[str] = Field(None, example="black")
    brand: Optional[str] = Field(None, example="HP")
    image_url: Optional[str] = Field(None, example=None)

class ItemUpdate(BaseModel):
    item_name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    color: Optional[str] = None
    brand: Optional[str] = None
    location: Optional[str] = None
    date: Optional[str] = None
    status: Optional[ItemStatus] = None
    image_url: Optional[str] = None

class ItemStatusUpdate(BaseModel):
    status: ItemStatus = Field(..., example="returned")

class ItemResponse(BaseModel):
    id: str
    user_id: str
    type: str
    item_name: str
    description: str
    category: Optional[str] = None
    subcategory: Optional[str] = None
    color: Optional[str] = None
    brand: Optional[str] = None
    location: str
    date: str
    image_url: Optional[str] = None
    status: str = ItemStatus.ACTIVE.value
    ai_analysis: Optional[AIAnalysis] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
