import json
import re
import logging
import httpx
from fastapi import HTTPException
from app.config import settings

logger = logging.getLogger("uvicorn.error")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def _extract_json(text: str) -> dict:
    """Extract JSON object from string, handling markdown code fences."""
    if not text:
        return {}
    
    # Try regex match for ```json ... ``` or ``` ... ```
    json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if json_match:
        text = json_match.group(1)
    else:
        # Fallback to finding first '{' and last '}'
        start = text.find('{')
        end = text.rfind('}')
        if start != -1 and end != -1 and end > start:
            text = text[start:end+1]
            
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON from AI response: {text}. Error: {e}")
        raise ValueError("Invalid JSON response from AI model")

async def _call_openrouter(messages: list) -> str:
    """Make HTTP POST call to OpenRouter API."""
    if not settings.OPENROUTER_API_KEY:
        logger.error("OPENROUTER_API_KEY is not configured")
        raise HTTPException(
            status_code=503, 
            detail="AI Service Unavailable: OPENROUTER_API_KEY is not set"
        )
    
    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "AI Lost Found Backend"
    }
    
    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 500
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(OPENROUTER_URL, headers=headers, json=payload)
            
        if response.status_code != 200:
            logger.error(f"OpenRouter API returned error {response.status_code}: {response.text}")
            raise HTTPException(
                status_code=503,
                detail=f"OpenRouter service returned error: {response.status_code}"
            )
            
        res_data = response.json()
        choices = res_data.get("choices", [])
        if not choices:
            raise HTTPException(status_code=503, detail="Empty response from AI service")
            
        return choices[0]["message"]["content"]
    except httpx.RequestError as exc:
        logger.error(f"Network error calling OpenRouter API: {exc}")
        raise HTTPException(status_code=503, detail="Could not connect to OpenRouter AI service")

class OpenRouterService:
    @staticmethod
    async def categorize_item(item_name: str, description: str) -> dict:
        """Categorize item using AI model and return structured JSON."""
        system_prompt = (
            "You are an AI assistant for a Lost & Found management system. "
            "Analyze the given item name and description, and respond ONLY with a valid JSON object. "
            "Do not include any explanation or extra text outside the JSON object.\n\n"
            "Required JSON format:\n"
            "{\n"
            '  "category": "electronics | clothing | accessories | documents | personal_items | other",\n'
            '  "subcategory": "specific type e.g. mobile_phone, laptop, wallet, bag, keys, etc.",\n'
            '  "color": "primary color or unknown",\n'
            '  "brand": "brand name or unknown",\n'
            '  "keywords": ["keyword1", "keyword2", "keyword3"]\n'
            "}"
        )
        user_prompt = f"Item Name: {item_name}\nDescription: {description}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        raw_text = await _call_openrouter(messages)
        try:
            data = _extract_json(raw_text)
            return {
                "category": data.get("category", "other"),
                "subcategory": data.get("subcategory", "general"),
                "color": data.get("color", "unknown"),
                "brand": data.get("brand", "unknown"),
                "keywords": data.get("keywords", [])
            }
        except Exception:
            # Fallback if AI JSON parsing fails
            return {
                "category": "other",
                "subcategory": "general",
                "color": "unknown",
                "brand": "unknown",
                "keywords": [item_name]
            }

    @staticmethod
    async def improve_description(item_name: str, description: str) -> str:
        """Improve item description using AI and return JSON string."""
        system_prompt = (
            "You are an AI assistant for a Lost & Found management system. "
            "Improve the item description to make it clear, professional, and detailed for finding lost items. "
            "Respond ONLY with a valid JSON object with key 'improved_description'.\n\n"
            "Format:\n"
            '{\n  "improved_description": "A clear and descriptive summary..."\n}'
        )
        user_prompt = f"Item Name: {item_name}\nOriginal Description: {description}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        raw_text = await _call_openrouter(messages)
        try:
            data = _extract_json(raw_text)
            return data.get("improved_description", description)
        except Exception:
            return description

    @staticmethod
    async def compare_items(lost_item: dict, found_item: dict) -> dict:
        """Compare a lost item and a found item to generate match_score, likely_match, and reason."""
        system_prompt = (
            "You are an AI matching engine for a Lost & Found system. "
            "Compare the lost item report and the found item report. "
            "Analyze their item names, descriptions, categories, subcategories, colors, brands, locations, and dates. "
            "Calculate a match_score between 0 and 100 based on similarity. "
            "Determine likely_match as true if match_score >= 75, otherwise false. "
            "Provide a concise reason explaining the score.\n\n"
            "Respond ONLY with a valid JSON object in this format:\n"
            "{\n"
            '  "match_score": 92,\n'
            '  "likely_match": true,\n'
            '  "reason": "Detailed concise comparison explanation."\n'
            "}"
        )
        
        user_prompt = (
            f"LOST ITEM:\n"
            f"- Name: {lost_item.get('item_name')}\n"
            f"- Description: {lost_item.get('description')}\n"
            f"- Category: {lost_item.get('category')}\n"
            f"- Color: {lost_item.get('color')}\n"
            f"- Brand: {lost_item.get('brand')}\n"
            f"- Location: {lost_item.get('location')}\n"
            f"- Date: {lost_item.get('date')}\n\n"
            f"FOUND ITEM:\n"
            f"- Name: {found_item.get('item_name')}\n"
            f"- Description: {found_item.get('description')}\n"
            f"- Category: {found_item.get('category')}\n"
            f"- Color: {found_item.get('color')}\n"
            f"- Brand: {found_item.get('brand')}\n"
            f"- Location: {found_item.get('location')}\n"
            f"- Date: {found_item.get('date')}\n"
        )
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        raw_text = await _call_openrouter(messages)
        try:
            data = _extract_json(raw_text)
            score = int(data.get("match_score", 50))
            score = max(0, min(100, score))
            return {
                "match_score": score,
                "likely_match": bool(data.get("likely_match", score >= 75)),
                "reason": data.get("reason", "Compared lost and found reports.")
            }
        except Exception as e:
            logger.error(f"Error parsing compare_items AI response: {e}")
            return {
                "match_score": 50,
                "likely_match": False,
                "reason": "AI evaluation completed with fallback score."
            }

openrouter_service = OpenRouterService()
