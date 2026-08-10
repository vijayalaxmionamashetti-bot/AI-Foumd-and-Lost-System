import json
import logging
import re
import httpx
from fastapi import HTTPException
from app.config import settings

logger = logging.getLogger("uvicorn.error")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def _clean_json_response(raw_text: str) -> dict:
    """Extract and parse JSON safely from model response string."""
    text = raw_text.strip()
    # Strip markdown codeblock backticks if present
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n?", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\n?```$", "", text)
    
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON from AI response: {raw_text}")
        raise HTTPException(
            status_code=503,
            detail=f"Invalid JSON returned from AI service: {str(e)}"
        )

async def _call_openrouter(system_prompt: str, user_prompt: str) -> dict:
    """Send async request to OpenRouter API and return parsed JSON."""
    if not settings.OPENROUTER_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="OPENROUTER_API_KEY is not configured in environment variables."
        )

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://ai-lost-found-backend",
        "X-Title": "AI Lost Found Backend"
    }

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.2,
        "max_tokens": 1000
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(OPENROUTER_URL, headers=headers, json=payload)
            if response.status_code != 200:
                logger.error(f"OpenRouter API error {response.status_code}: {response.text}")
                raise HTTPException(
                    status_code=503,
                    detail=f"OpenRouter AI service error (HTTP {response.status_code})"
                )
            
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            return _clean_json_response(content)

    except httpx.RequestError as exc:
        logger.error(f"HTTP request error during OpenRouter API call: {exc}")
        raise HTTPException(
            status_code=503,
            detail="OpenRouter AI service is currently unreachable"
        )

async def categorize_item(item_name: str, description: str) -> dict:
    """Categorize item details using AI."""
    system_prompt = (
        "You are an AI assistant for a Lost & Found system. "
        "Analyze the provided item name and description and extract structured item info in JSON format. "
        "Output ONLY a valid JSON object with keys: "
        '"category", "subcategory", "color", "brand", "keywords". '
        '"keywords" must be a JSON array of strings.'
    )
    user_prompt = f"Item Name: {item_name}\nDescription: {description}"
    return await _call_openrouter(system_prompt, user_prompt)

async def improve_description(item_name: str, description: str) -> dict:
    """Improve item description using AI."""
    system_prompt = (
        "You are an AI assistant for a Lost & Found system. "
        "Improve and expand the provided item description to make it clear, detailed, and polite. "
        "Output ONLY a valid JSON object with key: "
        '"improved_description".'
    )
    user_prompt = f"Item Name: {item_name}\nOriginal Description: {description}"
    return await _call_openrouter(system_prompt, user_prompt)

async def compare_items(lost_item: dict, found_item: dict) -> dict:
    """Compare a lost item and a found item using AI and calculate a match score."""
    system_prompt = (
        "You are an AI assistant for a Lost & Found system. "
        "Compare the given Lost Item and Found Item based on item name, description, category, subcategory, color, brand, location, and date. "
        "Output ONLY a valid JSON object with keys:\n"
        '- "match_score": an integer from 0 to 100 representing similarity\n'
        '- "likely_match": boolean true if match_score >= 70, else false\n'
        '- "reason": a short human-readable string explaining the match evaluation'
    )
    user_prompt = (
        f"--- LOST ITEM ---\n"
        f"Name: {lost_item.get('item_name')}\n"
        f"Description: {lost_item.get('description')}\n"
        f"Category: {lost_item.get('category')}\n"
        f"Subcategory: {lost_item.get('subcategory')}\n"
        f"Color: {lost_item.get('color')}\n"
        f"Brand: {lost_item.get('brand')}\n"
        f"Location: {lost_item.get('location')}\n"
        f"Date: {lost_item.get('date')}\n\n"
        f"--- FOUND ITEM ---\n"
        f"Name: {found_item.get('item_name')}\n"
        f"Description: {found_item.get('description')}\n"
        f"Category: {found_item.get('category')}\n"
        f"Subcategory: {found_item.get('subcategory')}\n"
        f"Color: {found_item.get('color')}\n"
        f"Brand: {found_item.get('brand')}\n"
        f"Location: {found_item.get('location')}\n"
        f"Date: {found_item.get('date')}"
    )
    return await _call_openrouter(system_prompt, user_prompt)
