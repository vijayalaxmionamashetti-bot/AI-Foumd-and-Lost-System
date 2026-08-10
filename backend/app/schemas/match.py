from pydantic import BaseModel, Field
from typing import Optional, Any

class MatchResponse(BaseModel):
    id: Optional[str] = None
    lost_item_id: str
    found_item_id: str
    match_score: int = Field(..., description="Match score from 0 to 100")
    likely_match: bool
    reason: str
    created_at: Optional[Any] = None
