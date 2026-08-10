from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from app.database import matches_collection
from app.schemas.match import MatchResponse
from app.utils.helpers import parse_object_id, serialize_doc

router = APIRouter(prefix="/api/matches", tags=["Matches"])

@router.get(
    "",
    response_model=List[MatchResponse],
    summary="Get saved matches",
    description="Returns saved item match results with optional filtering by likely_match status."
)
async def get_matches(
    likely_match: Optional[bool] = Query(None, description="Filter by likely_match=true/false")
):
    if matches_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    query = {}
    if likely_match is not None:
        query["likely_match"] = likely_match

    cursor = matches_collection.find(query).sort("created_at", -1)
    return [serialize_doc(doc) for doc in cursor]

@router.get(
    "/{match_id}",
    response_model=MatchResponse,
    summary="Get single match record",
    description="Returns details of a specific match record by ID."
)
async def get_match(match_id: str):
    obj_id = parse_object_id(match_id)
    if matches_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    match_doc = matches_collection.find_one({"_id": obj_id})
    if not match_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match record not found")

    return serialize_doc(match_doc)

@router.delete(
    "/{match_id}",
    summary="Delete match record",
    description="Deletes a saved match record by ID."
)
async def delete_match(match_id: str):
    obj_id = parse_object_id(match_id)
    if matches_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    result = matches_collection.delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match record not found")

    return {"message": "Match deleted successfully"}
