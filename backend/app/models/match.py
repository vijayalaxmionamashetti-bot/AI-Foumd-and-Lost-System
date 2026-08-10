from datetime import datetime
from bson import ObjectId

def create_match_doc(
    lost_item_id: ObjectId,
    found_item_id: ObjectId,
    match_score: int,
    likely_match: bool,
    reason: str
) -> dict:
    """Create a MongoDB match document dictionary."""
    return {
        "lost_item_id": lost_item_id,
        "found_item_id": found_item_id,
        "match_score": match_score,
        "likely_match": likely_match,
        "reason": reason,
        "created_at": datetime.utcnow()
    }
