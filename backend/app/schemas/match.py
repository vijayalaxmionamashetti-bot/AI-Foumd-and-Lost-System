from pydantic import BaseModel, Field
from typing import List, Optional, Any

class MatchRequest(BaseModel):
    lost_item_id: str = Field(..., example="64d3f7f8b9e1a2b3c4d5e6f7")
    found_item_id: str = Field(..., example="64d3f7f8b9e1a2b3c4d5e6f8")

class MatchResponse(BaseModel):
    match_score: int = Field(..., example=92)
    likely_match: bool = Field(..., example=True)
    reason: str = Field(..., example="Both reports describe a black HP laptop bag and were reported near the same location on the same date.")

class MatchRecordResponse(BaseModel):
    id: str
    lost_item_id: str
    found_item_id: str
    match_score: int
    likely_match: bool
    reason: str
    created_at: Optional[Any] = None

class ItemMatchCandidate(BaseModel):
    item_id: str
    match_score: int
    likely_match: bool
    reason: str

class ItemMatchesListResponse(BaseModel):
    item_id: str
    matches: List[ItemMatchCandidate]
