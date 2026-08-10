from pydantic import BaseModel, Field
from typing import List, Optional

class CategorizeRequest(BaseModel):
    item_name: str = Field(..., example="Black Samsung phone")
    description: str = Field(..., example="Black Samsung mobile phone found near the cafeteria.")

class CategorizeResponse(BaseModel):
    category: str = Field(..., example="electronics")
    subcategory: Optional[str] = Field(None, example="mobile_phone")
    color: Optional[str] = Field(None, example="black")
    brand: Optional[str] = Field(None, example="Samsung")
    keywords: List[str] = Field(default_factory=list, example=["phone", "Samsung", "black"])

class DescriptionRequest(BaseModel):
    item_name: str = Field(..., example="black bag")
    description: str = Field(..., example="bag found near library")

class DescriptionResponse(BaseModel):
    improved_description: str = Field(..., example="A black backpack was found near the college library.")

class MatchRequest(BaseModel):
    lost_item_id: str = Field(..., example="60c72b2f9b1d8b2b908b4567")
    found_item_id: str = Field(..., example="60c72b2f9b1d8b2b908b4568")

class CandidateMatchItem(BaseModel):
    item_id: str
    match_score: int
    likely_match: bool
    reason: str

class AutoMatchSearchResponse(BaseModel):
    item_id: str
    matches: List[CandidateMatchItem]
