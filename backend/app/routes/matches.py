from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from app.database import matches_collection
from app.schemas.match import MatchRecordResponse
from app.utils.helpers import validate_object_id, serialize_doc

router = APIRouter(prefix="/api/matches", tags=["Matches"])

@router.get(
    "",
    response_model=List[MatchRecordResponse],
    summary="Get saved matches",
    description="Returns saved match records from database with optional filter for likely_match=true."
)
async def get_matches(likely_match: Optional[bool] = Query(None, description="Filter by likely_match status")):
    query = {}
    if likely_match is not None:
        query["likely_match"] = likely_match
        
    cursor = matches_collection.find(query).sort("created_at", -1)
    matches = [serialize_doc(doc) for doc in cursor]
    return matches

@router.get(
    "/{match_id}",
    response_model=MatchRecordResponse,
    summary="Get specific match record",
    description="Returns detailed information of a saved match record by ID."
)
async def get_match(match_id: str):
    obj_id = validate_object_id(match_id)
    match_doc = matches_collection.find_one({"_id": obj_id})
    if not match_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match record not found"
        )
    return serialize_doc(match_doc)

@router.delete(
    "/{match_id}",
    summary="Delete match record",
    description="Deletes a saved match record by ID."
)
async def delete_match(match_id: str):
    obj_id = validate_object_id(match_id)
    result = matches_collection.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match record not found"
        )
    return {"message": "Match record deleted successfully"}
