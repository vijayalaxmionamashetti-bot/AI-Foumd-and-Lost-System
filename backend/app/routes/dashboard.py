from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.database import items_collection, matches_collection

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

class DashboardStatsResponse(BaseModel):
    total_items: int = Field(..., example=100)
    lost_items: int = Field(..., example=60)
    found_items: int = Field(..., example=40)
    active_items: int = Field(..., example=75)
    possible_matches: int = Field(..., example=15)
    claimed_items: int = Field(..., example=5)
    returned_items: int = Field(..., example=20)
    closed_items: int = Field(..., example=10)

@router.get(
    "/stats",
    response_model=DashboardStatsResponse,
    summary="Get dashboard statistics",
    description="Calculates item counts, statuses, and match statistics from MongoDB."
)
async def get_dashboard_stats():
    total_items = items_collection.count_documents({})
    lost_items = items_collection.count_documents({"type": "lost"})
    found_items = items_collection.count_documents({"type": "found"})
    
    active_items = items_collection.count_documents({"status": "active"})
    possible_matches = items_collection.count_documents({"status": "possible_match"})
    claimed_items = items_collection.count_documents({"status": "claimed"})
    returned_items = items_collection.count_documents({"status": "returned"})
    closed_items = items_collection.count_documents({"status": "closed"})
    
    return DashboardStatsResponse(
        total_items=total_items,
        lost_items=lost_items,
        found_items=found_items,
        active_items=active_items,
        possible_matches=possible_matches,
        claimed_items=claimed_items,
        returned_items=returned_items,
        closed_items=closed_items
    )
