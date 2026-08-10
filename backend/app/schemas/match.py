from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

class MatchRequest(BaseModel):
    lost_item_id: str = Field(..., example="64d1f2a3b4c5d6e7f8a9b0c1")
    found_item_id: str = Field(..., example="64d1f2a3b4c5d6e7f8a9b0c2")

class MatchResponse(BaseModel):
    id: str
    lost_item_id: str
    found_item_id: str
    match_score: int
    likely_match: bool
    reason: str
    created_at: Optional[datetime] = None

class CategorizeRequest(BaseModel):
    item_name: str = Field(..., example="Black Samsung phone")
    description: str = Field(..., example="Black Samsung mobile phone found near the cafeteria.")

class CategorizeResponse(BaseModel):
    category: str
    subcategory: Optional[str] = None
    color: Optional[str] = None
    brand: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)

class DescriptionRequest(BaseModel):
    item_name: str = Field(..., example="black bag")
    description: str = Field(..., example="bag found near library")

class DescriptionResponse(BaseModel):
    improved_description: str

class ItemMatchCandidate(BaseModel):
    item_id: str
    match_score: int
    likely_match: bool
    reason: str

class AutomaticMatchesResponse(BaseModel):
    item_id: str
    matches: List[ItemMatchCandidate]
