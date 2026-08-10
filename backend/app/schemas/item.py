from pydantic import BaseModel, Field
from typing import Optional, Any, Dict
from datetime import datetime

class ItemCreate(BaseModel):
    user_id: str = Field(..., example="64d3f7f8b9e1a2b3c4d5e6f7")
    type: str = Field(..., example="lost", description="Must be 'lost' or 'found'")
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
    status: Optional[str] = Field(None, description="Allowed: active, possible_match, claimed, returned, closed")
    image_url: Optional[str] = None

class ItemStatusUpdate(BaseModel):
    status: str = Field(..., example="returned", description="Allowed: active, possible_match, claimed, returned, closed")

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
    status: str = "active"
    ai_analysis: Optional[Dict[str, Any]] = None
    created_at: Optional[Any] = None
    updated_at: Optional[Any] = None
