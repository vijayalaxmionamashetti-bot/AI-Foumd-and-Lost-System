from fastapi import APIRouter, HTTPException, status
from typing import List
from app.database import items_collection, matches_collection
from app.schemas.ai import (
    CategorizeRequest, CategorizeResponse,
    DescriptionRequest, DescriptionResponse,
    MatchRequest, AutoMatchSearchResponse, CandidateMatchItem
)
from app.schemas.match import MatchResponse
from app.services import openrouter_service
from app.models.match import create_match_doc
from app.utils.helpers import parse_object_id, serialize_doc

router = APIRouter(tags=["AI"])

@router.post(
    "/api/ai/categorize",
    response_model=CategorizeResponse,
    summary="AI Item Categorization",
    description="Uses OpenRouter AI to categorize item name & description into category, subcategory, color, brand, and keywords."
)
async def ai_categorize(req: CategorizeRequest):
    result = await openrouter_service.categorize_item(req.item_name, req.description)
    return CategorizeResponse(
        category=result.get("category", "other"),
        subcategory=result.get("subcategory"),
        color=result.get("color"),
        brand=result.get("brand"),
        keywords=result.get("keywords", [])
    )

@router.post(
    "/api/ai/improve-description",
    response_model=DescriptionResponse,
    summary="AI Description Improvement",
    description="Uses OpenRouter AI to polish and expand an item description."
)
async def ai_improve_description(req: DescriptionRequest):
    improved = await openrouter_service.generate_description(req.item_name, req.description)
    return DescriptionResponse(improved_description=improved)

@router.post(
    "/api/ai/match",
    response_model=MatchResponse,
    summary="AI Item Matching",
    description="Compares a lost item and a found item using AI, saves match result to MongoDB, and returns match score."
)
async def ai_match_items(req: MatchRequest):
    if items_collection is None or matches_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    lost_id = parse_object_id(req.lost_item_id)
    found_id = parse_object_id(req.found_item_id)

    lost_item = items_collection.find_one({"_id": lost_id})
    found_item = items_collection.find_one({"_id": found_id})

    if not lost_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Lost item {req.lost_item_id} not found")
    if not found_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Found item {req.found_item_id} not found")

    # Validate item types: one lost, one found
    type1 = lost_item.get("type", "").lower()
    type2 = found_item.get("type", "").lower()

    if type1 == type2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Match comparison requires one 'lost' item and one 'found' item. Provided items have types '{type1}' and '{type2}'."
        )

    # Re-orient if necessary so lost is lost and found is found
    if type1 == "found" and type2 == "lost":
        lost_item, found_item = found_item, lost_item
        lost_id, found_id = found_id, lost_id

    # Send to OpenRouter for comparison
    analysis = await openrouter_service.compare_items(
        serialize_doc(lost_item),
        serialize_doc(found_item)
    )

    match_score = int(analysis.get("match_score", 0))
    likely_match = bool(analysis.get("likely_match", False))
    reason = str(analysis.get("reason", "No reason provided."))

    match_doc = create_match_doc(
        lost_item_id=lost_id,
        found_item_id=found_id,
        match_score=match_score,
        likely_match=likely_match,
        reason=reason
    )

    res = matches_collection.insert_one(match_doc)
    created_match = matches_collection.find_one({"_id": res.inserted_id})

    serialized = serialize_doc(created_match)
    return MatchResponse(
        id=serialized["id"],
        lost_item_id=serialized["lost_item_id"],
        found_item_id=serialized["found_item_id"],
        match_score=serialized["match_score"],
        likely_match=serialized["likely_match"],
        reason=serialized["reason"],
        created_at=serialized.get("created_at")
    )

@router.get(
    "/api/items/{item_id}/matches",
    response_model=AutoMatchSearchResponse,
    summary="Automatic Match Search for Item",
    description="Finds candidate active items of opposite report type and evaluates top candidates using AI."
)
async def auto_match_search(item_id: str):
    obj_id = parse_object_id(item_id)
    if items_collection is None:
        raise HTTPException(status_code=500, detail="Database operation failed")

    target_item = items_collection.find_one({"_id": obj_id})
    if not target_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    target_type = target_item.get("type", "").lower()
    opposite_type = "found" if target_type == "lost" else "lost"

    # Find candidates with status active or possible_match
    candidates_cursor = items_collection.find({
        "_id": {"$ne": obj_id},
        "type": opposite_type,
        "status": {"$in": ["active", "possible_match"]}
    }).limit(10)

    candidates = list(candidates_cursor)
    matched_results: List[CandidateMatchItem] = []

    for candidate in candidates:
        candidate_serialized = serialize_doc(candidate)
        target_serialized = serialize_doc(target_item)

        if target_type == "lost":
            lost_doc, found_doc = target_serialized, candidate_serialized
        else:
            lost_doc, found_doc = candidate_serialized, target_serialized

        analysis = await openrouter_service.compare_items(lost_doc, found_doc)
        
        matched_results.append(CandidateMatchItem(
            item_id=candidate_serialized["id"],
            match_score=int(analysis.get("match_score", 0)),
            likely_match=bool(analysis.get("likely_match", False)),
            reason=str(analysis.get("reason", ""))
        ))

    # Sort descending by match score and limit to top 5
    matched_results.sort(key=lambda x: x.match_score, reverse=True)
    top_matches = matched_results[:5]

    return AutoMatchSearchResponse(
        item_id=item_id,
        matches=top_matches
    )
