from fastapi import APIRouter, HTTPException, status
from app.database import items_collection, matches_collection
from app.services.openrouter_service import openrouter_service
from app.schemas.ai import CategorizeRequest, CategorizeResponse, DescriptionRequest, DescriptionResponse
from app.schemas.match import MatchRequest, MatchResponse, ItemMatchesListResponse, ItemMatchCandidate
from app.models.match import create_match_doc
from app.utils.helpers import validate_object_id, serialize_doc

router = APIRouter(tags=["AI Integration"])

@router.post(
    "/api/ai/categorize",
    response_model=CategorizeResponse,
    summary="AI Item Categorization",
    description="Analyzes item name and description using OpenRouter AI to determine category, subcategory, color, brand, and keywords."
)
async def categorize_item(payload: CategorizeRequest):
    result = await openrouter_service.categorize_item(
        item_name=payload.item_name,
        description=payload.description
    )
    return CategorizeResponse(**result)

@router.post(
    "/api/ai/improve-description",
    response_model=DescriptionResponse,
    summary="AI Description Improvement",
    description="Enhances item description for clarity and detail using OpenRouter AI."
)
async def improve_description(payload: DescriptionRequest):
    improved = await openrouter_service.improve_description(
        item_name=payload.item_name,
        description=payload.description
    )
    return DescriptionResponse(improved_description=improved)

@router.post(
    "/api/ai/match",
    response_model=MatchResponse,
    summary="AI Item Matching",
    description="Compares a specific lost item and found item using AI to generate a match score, likely match status, and reason. Saves match result to database."
)
async def match_items(payload: MatchRequest):
    lost_obj_id = validate_object_id(payload.lost_item_id)
    found_obj_id = validate_object_id(payload.found_item_id)
    
    item1 = items_collection.find_one({"_id": lost_obj_id})
    item2 = items_collection.find_one({"_id": found_obj_id})
    
    if not item1 or not item2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or both items not found"
        )
        
    type1 = item1.get("type", "").lower()
    type2 = item2.get("type", "").lower()
    
    if type1 == "lost" and type2 == "found":
        lost_item, found_item = item1, item2
    elif type1 == "found" and type2 == "lost":
        lost_item, found_item = item2, item1
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Matching requires one item of type 'lost' and one item of type 'found'"
        )
        
    comparison = await openrouter_service.compare_items(lost_item, found_item)
    
    # Save match to MongoDB
    match_doc = create_match_doc(
        lost_item_id=lost_item["_id"],
        found_item_id=found_item["_id"],
        match_score=comparison["match_score"],
        likely_match=comparison["likely_match"],
        reason=comparison["reason"]
    )
    matches_collection.insert_one(match_doc)
    
    return MatchResponse(
        match_score=comparison["match_score"],
        likely_match=comparison["likely_match"],
        reason=comparison["reason"]
    )

@router.get(
    "/api/items/{item_id}/matches",
    response_model=ItemMatchesListResponse,
    summary="Automatic Match Search",
    description="Searches active candidate items of opposite type (up to top 5) and uses AI to compare and rank matches."
)
async def find_matches_for_item(item_id: str):
    obj_id = validate_object_id(item_id)
    target_item = items_collection.find_one({"_id": obj_id})
    if not target_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
        
    target_type = target_item.get("type", "").lower()
    opposite_type = "found" if target_type == "lost" else "lost"
    
    # Query active candidate items of opposite type
    candidate_cursor = items_collection.find({
        "type": opposite_type,
        "status": "active",
        "_id": {"$ne": obj_id}
    }).limit(5)
    
    candidates = list(candidate_cursor)
    match_results = []
    
    for candidate in candidates:
        if target_type == "lost":
            lost_item, found_item = target_item, candidate
        else:
            lost_item, found_item = candidate, target_item
            
        comparison = await openrouter_service.compare_items(lost_item, found_item)
        
        match_results.append(
            ItemMatchCandidate(
                item_id=str(candidate["_id"]),
                match_score=comparison["match_score"],
                likely_match=comparison["likely_match"],
                reason=comparison["reason"]
            )
        )
        
    # Sort matches by match_score descending
    match_results.sort(key=lambda x: x.match_score, reverse=True)
    
    return ItemMatchesListResponse(
        item_id=item_id,
        matches=match_results
    )
