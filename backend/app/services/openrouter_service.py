import json
import logging
import httpx
from fastapi import HTTPException, status
from app.config import settings

logger = logging.getLogger("uvicorn.error")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def _clean_json_string(text: str) -> str:
    """Strips markdown code blocks from LLM JSON responses."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text

async def call_openrouter_api(system_prompt: str, user_prompt: str) -> dict:
    """Helper to send prompt to OpenRouter API and extract JSON response."""
    if not settings.OPENROUTER_API_KEY:
        logger.error("OPENROUTER_API_KEY is missing")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not configured (missing API key)."
        )
    
    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://localhost:8000",
        "X-Title": "AI Smart Lost and Found System"
    }

    model = settings.OPENROUTER_MODEL or "google/gemini-2.5-flash"

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.2,
        "max_tokens": 1000
    }

    fallback_models = [
        "meta-llama/llama-3.3-70b-instruct:free",
        "google/gemini-2.0-flash-lite-001",
        "deepseek/deepseek-r1:free"
    ]

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(OPENROUTER_URL, headers=headers, json=payload)
            
            if response.status_code != 200:
                logger.error(f"OpenRouter returned status {response.status_code}: {response.text}")
                # Try fallback free models if configured model failed (e.g. 402 credits error, 404, 400)
                for fb_model in fallback_models:
                    if fb_model != model:
                        logger.info(f"Attempting fallback model: {fb_model}")
                        payload["model"] = fb_model
                        response = await client.post(OPENROUTER_URL, headers=headers, json=payload)
                        if response.status_code == 200:
                            break

            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="OpenRouter AI service error"
                )

            data = response.json()
            content = data["choices"][0]["message"]["content"]
            cleaned_content = _clean_json_string(content)
            return json.loads(cleaned_content)

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON from AI response: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service returned invalid JSON response format."
        )
    except httpx.HTTPError as e:
        logger.error(f"HTTP error during OpenRouter call: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OpenRouter service communication failed."
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in OpenRouter service: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OpenRouter error"
        )

async def categorize_item(item_name: str, description: str) -> dict:
    """Categorize item details into structured attributes."""
    system_prompt = (
        "You are an AI assistant for a Lost & Found management system. "
        "Analyze the provided item name and description and extract structured JSON ONLY. "
        "Return a JSON object with exactly the following keys: "
        "'category' (e.g. electronics, clothing, accessories, books, keys, wallet, other), "
        "'subcategory' (e.g. mobile_phone, laptop, backpack, coat), "
        "'color' (e.g. black, blue, silver, red or null), "
        "'brand' (e.g. Samsung, Apple, HP, Nike or null), "
        "'keywords' (a list of string keywords)."
    )
    user_prompt = f"Item Name: {item_name}\nDescription: {description}"
    return await call_openrouter_api(system_prompt, user_prompt)

async def generate_description(item_name: str, description: str) -> str:
    """Generate an enhanced item description."""
    system_prompt = (
        "You are an AI assistant for a Lost & Found management system. "
        "Improve and expand the brief item description provided by the user into a clear, professional, concise summary. "
        "Return a JSON object with exactly one key: 'improved_description'."
    )
    user_prompt = f"Item Name: {item_name}\nOriginal Description: {description}"
    result = await call_openrouter_api(system_prompt, user_prompt)
    return result.get("improved_description", description)

async def compare_items(lost_item: dict, found_item: dict) -> dict:
    """Compare a lost item document with a found item document to assess similarity."""
    system_prompt = (
        "You are an AI matching engine for a Lost & Found system. "
        "Compare the lost item details with the found item details. "
        "Assess whether they are likely the same physical item based on item name, description, category, brand, color, location, and date. "
        "Return a JSON object with exactly the following keys: "
        "'match_score' (an integer from 0 to 100 representing similarity confidence), "
        "'likely_match' (boolean: true if match_score >= 70, else false), "
        "'reason' (a concise 1-2 sentence explanation of why they match or differ)."
    )

    user_prompt = (
        f"LOST ITEM:\n"
        f"Item Name: {lost_item.get('item_name')}\n"
        f"Description: {lost_item.get('description')}\n"
        f"Category: {lost_item.get('category')}\n"
        f"Brand: {lost_item.get('brand')}\n"
        f"Color: {lost_item.get('color')}\n"
        f"Location: {lost_item.get('location')}\n"
        f"Date: {lost_item.get('date')}\n\n"
        f"FOUND ITEM:\n"
        f"Item Name: {found_item.get('item_name')}\n"
        f"Description: {found_item.get('description')}\n"
        f"Category: {found_item.get('category')}\n"
        f"Brand: {found_item.get('brand')}\n"
        f"Color: {found_item.get('color')}\n"
        f"Location: {found_item.get('location')}\n"
        f"Date: {found_item.get('date')}"
    )

    return await call_openrouter_api(system_prompt, user_prompt)

async def analyze_item(item_name: str, description: str) -> dict:
    """Alias for categorize_item for general item analysis."""
    return await categorize_item(item_name, description)
