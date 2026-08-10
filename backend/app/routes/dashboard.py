from fastapi import APIRouter, HTTPException
from app.database import items_collection
from app.models.item import ItemType, ItemStatus

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get(
    "/stats",
    summary="Get dashboard metrics",
    description="Calculate and return overall item counts, lost vs found totals, and status breakdowns."
)
async def get_dashboard_stats():
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    total_items = items_collection.count_documents({})
    lost_items = items_collection.count_documents({"type": ItemType.LOST.value})
    found_items = items_collection.count_documents({"type": ItemType.FOUND.value})

    active_items = items_collection.count_documents({"status": ItemStatus.ACTIVE.value})
    possible_matches = items_collection.count_documents({"status": ItemStatus.POSSIBLE_MATCH.value})
    claimed_items = items_collection.count_documents({"status": ItemStatus.CLAIMED.value})
    returned_items = items_collection.count_documents({"status": ItemStatus.RETURNED.value})
    closed_items = items_collection.count_documents({"status": ItemStatus.CLOSED.value})

    return {
        "total_items": total_items,
        "lost_items": lost_items,
        "found_items": found_items,
        "active_items": active_items,
        "possible_matches": possible_matches,
        "claimed_items": claimed_items,
        "returned_items": returned_items,
        "closed_items": closed_items
    }
