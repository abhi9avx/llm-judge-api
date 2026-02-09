import json
import asyncio
import httpx
from typing import Dict, Any, Optional
from app.core.config import settings
from app.utils.logger import logger
from app.schemas.eval_schema import EvalRequest

class GeminiError(Exception):
    """Base exception for Gemini API errors."""
    pass

class GeminiParsingError(GeminiError):
    """Raised when Gemini response cannot be parsed as JSON."""
    pass

class GeminiAPIError(GeminiError):
    """Raised when the Gemini API returns an error status code."""
    pass

async def evaluate_with_gemini(
    prompt: str, 
    model: Optional[str] = None, 
    api_key: Optional[str] = None, 
    temperature: float = 0.0,
    retries: int = 3, 
    timeout: float = 30.0
) -> Dict[str, Any]:
    """
    Call Gemini API using REST with httpx.
    """
    selected_api_key = api_key or settings.GEMINI_API_KEY
    selected_model = model or settings.GEMINI_MODEL

    if not selected_api_key:
        raise GeminiError("GEMINI_API_KEY is not set.")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{selected_model}:generateContent?key={selected_api_key}"
    
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "response_mime_type": "application/json",
            "temperature": temperature
        }
    }

    last_exception = None
    for attempt in range(retries):
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                logger.info(f"Calling Gemini API ({selected_model}) (Attempt {attempt + 1}/{retries})...")
                response = await client.post(url, headers=headers, json=payload)
                
                if response.status_code != 200:
                    logger.error(f"Gemini API error {response.status_code}: {response.text}")
                    raise GeminiAPIError(f"Gemini API returned status {response.status_code}: {response.text}")
                
                data = response.json()
                
                try:
                    text_content = data['candidates'][0]['content']['parts'][0]['text']
                    return json.loads(text_content)
                except (KeyError, IndexError, json.JSONDecodeError) as e:
                    logger.error(f"Failed to parse Gemini response: {str(e)}. Raw data: {data}")
                    raise GeminiParsingError(f"Could not extract or parse JSON from Gemini response: {str(e)}")
                    
        except (httpx.RequestError, GeminiAPIError) as e:
            last_exception = e
            logger.warning(f"Gemini API request failed (Attempt {attempt + 1}): {str(e)}")
            if attempt < retries - 1:
                wait_time = 2 ** attempt
                await asyncio.sleep(wait_time)
            continue
            
    raise GeminiError(f"Failed to get response from Gemini after {retries} attempts. Last error: {str(last_exception)}")

class GeminiJudge:
    async def evaluate(self, request: EvalRequest) -> dict:
        from app.metrics.metric_engine import metric_engine
        prompt = metric_engine.build_prompt(request)
        return await evaluate_with_gemini(
            prompt=prompt,
            model=request.model,
            api_key=request.api_key,
            temperature=request.temperature
        )

gemini_judge = GeminiJudge()
