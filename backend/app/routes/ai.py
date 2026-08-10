from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from bson import ObjectId

from app.database import items_collection, matches_collection
from app.models.item import ItemType, ItemStatus
from app.schemas.match import (
    CategorizeRequest, CategorizeResponse,
    DescriptionRequest, DescriptionResponse,
    MatchRequest, MatchResponse,
    AutomaticMatchesResponse, ItemMatchCandidate
)
from app.services import openrouter_service
from app.utils.helpers import to_object_id, serialize_doc

router = APIRouter(prefix="", tags=["AI Features"])

@router.post(
    "/api/ai/categorize",
    response_model=CategorizeResponse,
    summary="AI Item Categorization",
    description="Analyze item name & description using OpenRouter AI and extract structured category info."
)
async def categorize_item(payload: CategorizeRequest):
    res = await openrouter_service.categorize_item(payload.item_name, payload.description)
    return CategorizeResponse(
        category=res.get("category", "uncategorized"),
        subcategory=res.get("subcategory"),
        color=res.get("color"),
        brand=res.get("brand"),
        keywords=res.get("keywords", [])
    )

@router.post(
    "/api/ai/improve-description",
    response_model=DescriptionResponse,
    summary="AI Description Improvement",
    description="Enhance user item description into a clear, detailed, and polite report using OpenRouter AI."
)
async def improve_description(payload: DescriptionRequest):
    res = await openrouter_service.improve_description(payload.item_name, payload.description)
    return DescriptionResponse(
        improved_description=res.get("improved_description", payload.description)
    )

@router.post(
    "/api/ai/match",
    response_model=MatchResponse,
    status_code=status.HTTP_201_CREATED,
    summary="AI Item Matching",
    description="Compare a lost item and a found item using AI, generate match score & reason, and store in DB."
)
async def match_items(payload: MatchRequest):
    if items_collection is None or matches_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    lost_obj_id = to_object_id(payload.lost_item_id)
    found_obj_id = to_object_id(payload.found_item_id)

    item1 = items_collection.find_one({"_id": lost_obj_id})
    item2 = items_collection.find_one({"_id": found_obj_id})

    if not item1:
        raise HTTPException(status_code=404, detail=f"Lost item with ID '{payload.lost_item_id}' not found")
    if not item2:
        raise HTTPException(status_code=404, detail=f"Found item with ID '{payload.found_item_id}' not found")

    # Determine lost vs found items regardless of order provided
    lost_item = None
    found_item = None

    if item1.get("type") == ItemType.LOST.value and item2.get("type") == ItemType.FOUND.value:
        lost_item = item1
        found_item = item2
    elif item1.get("type") == ItemType.FOUND.value and item2.get("type") == ItemType.LOST.value:
        lost_item = item2
        found_item = item1
    else:
        raise HTTPException(
            status_code=400,
            detail="Matching requires one item of type 'lost' and one item of type 'found'"
        )

    # Call AI comparison service
    comparison = await openrouter_service.compare_items(lost_item, found_item)

    score = int(comparison.get("match_score", 0))
    likely = bool(comparison.get("likely_match", score >= 70))
    reason = str(comparison.get("reason", "Items evaluated by AI."))

    match_doc = {
        "lost_item_id": lost_item["_id"],
        "found_item_id": found_item["_id"],
        "match_score": score,
        "likely_match": likely,
        "reason": reason,
        "created_at": datetime.now(timezone.utc)
    }

    result = matches_collection.insert_one(match_doc)
    match_doc["_id"] = result.inserted_id

    # If likely match, update item statuses to possible_match if active
    if likely:
        now = datetime.now(timezone.utc)
        items_collection.update_many(
            {"_id": {"$in": [lost_item["_id"], found_item["_id"]]}, "status": ItemStatus.ACTIVE.value},
            {"$set": {"status": ItemStatus.POSSIBLE_MATCH.value, "updated_at": now}}
        )

    return MatchResponse(**serialize_doc(match_doc))

@router.get(
    "/api/items/{item_id}/matches",
    response_model=AutomaticMatchesResponse,
    summary="Automatic Match Search",
    description="Compare target item against top 5 candidate items of opposing type using AI."
)
async def find_item_matches(item_id: str):
    if items_collection is None:
        raise HTTPException(status_code=503, detail="Database operation failed")

    obj_id = to_object_id(item_id)
    target_item = items_collection.find_one({"_id": obj_id})

    if not target_item:
        raise HTTPException(status_code=404, detail=f"Item with ID '{item_id}' not found")

    target_type = target_item.get("type")
    opposite_type = ItemType.FOUND.value if target_type == ItemType.LOST.value else ItemType.LOST.value

    # Find active candidates of opposite type (limit top 5)
    candidates = list(items_collection.find({
        "type": opposite_type,
        "status": {"$in": [ItemStatus.ACTIVE.value, ItemStatus.POSSIBLE_MATCH.value]},
        "_id": {"$ne": obj_id}
    }).limit(5))

    match_results = []

    for candidate in candidates:
        if target_type == ItemType.LOST.value:
            lost_item = target_item
            found_item = candidate
        else:
            lost_item = candidate
            found_item = target_item

        try:
            comparison = await openrouter_service.compare_items(lost_item, found_item)
            candidate_id = str(candidate["_id"])
            match_results.append(ItemMatchCandidate(
                item_id=candidate_id,
                match_score=int(comparison.get("match_score", 0)),
                likely_match=bool(comparison.get("likely_match", False)),
                reason=str(comparison.get("reason", ""))
            ))
        except Exception as e:
            continue

    # Sort results by match_score descending
    match_results.sort(key=lambda x: x.match_score, reverse=True)

    return AutomaticMatchesResponse(
        item_id=item_id,
        matches=match_results
    )
