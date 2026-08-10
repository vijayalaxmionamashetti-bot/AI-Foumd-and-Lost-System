from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.database import matches_collection
from app.schemas.match import MatchResponse
from app.utils.helpers import to_object_id, serialize_doc

router = APIRouter(prefix="/api/matches", tags=["Matches"])

@router.get(
    "",
    response_model=List[MatchResponse],
    summary="Get saved match records",
    description="Retrieve saved item match records with optional likely_match filter."
)
async def get_matches(
    likely_match: Optional[bool] = Query(None, description="Filter matches by likely_match status (true/false)")
):
    if matches_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    query = {}
    if likely_match is not None:
        query["likely_match"] = likely_match

    cursor = matches_collection.find(query).sort("created_at", -1)
    return [MatchResponse(**serialize_doc(doc)) for doc in cursor]

@router.get(
    "/{match_id}",
    response_model=MatchResponse,
    summary="Get single match by ID",
    description="Retrieve detailed match record by match_id."
)
async def get_match(match_id: str):
    if matches_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(match_id)
    doc = matches_collection.find_one({"_id": obj_id})

    if not doc:
        raise HTTPException(status_code=404, detail=f"Match record with ID '{match_id}' not found")

    return MatchResponse(**serialize_doc(doc))

@router.delete(
    "/{match_id}",
    summary="Delete match record",
    description="Delete saved match record by match_id."
)
async def delete_match(match_id: str):
    if matches_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(match_id)
    result = matches_collection.delete_one({"_id": obj_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail=f"Match record with ID '{match_id}' not found")

    return {"message": "Match deleted successfully"}
