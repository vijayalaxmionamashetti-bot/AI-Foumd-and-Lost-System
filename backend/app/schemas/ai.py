from pydantic import BaseModel, Field
from typing import List, Optional

class CategorizeRequest(BaseModel):
    item_name: str = Field(..., example="Black Samsung phone")
    description: str = Field(..., example="Black Samsung mobile phone found near the cafeteria.")

class CategorizeResponse(BaseModel):
    category: str = Field(..., example="electronics")
    subcategory: str = Field(..., example="mobile_phone")
    color: str = Field(..., example="black")
    brand: str = Field(..., example="Samsung")
    keywords: List[str] = Field(default_factory=list, example=["phone", "Samsung", "black"])

class DescriptionRequest(BaseModel):
    item_name: str = Field(..., example="black bag")
    description: str = Field(..., example="bag found near library")

class DescriptionResponse(BaseModel):
    improved_description: str = Field(..., example="A black backpack was found near the college library.")
