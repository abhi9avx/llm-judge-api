import json
import asyncio
from typing import Dict, Any, Optional
from openai import AsyncOpenAI
from app.core.config import settings
from app.utils.logger import logger
from app.schemas.eval_schema import EvalRequest

class OpenAIError(Exception):
    """Base exception for OpenAI API errors."""
    pass

async def evaluate_with_openai(
    prompt: str, 
    model: Optional[str] = None, 
    api_key: Optional[str] = None, 
    temperature: float = 0.0,
    retries: int = 3
) -> Dict[str, Any]:
    """
    Call OpenAI API using AsyncOpenAI client.
    """
    selected_api_key = api_key or settings.OPENAI_API_KEY
    selected_model = model or settings.OPENAI_MODEL

    if not selected_api_key:
        raise OpenAIError("OPENAI_API_KEY is not set.")

    client = AsyncOpenAI(api_key=selected_api_key)

    for attempt in range(retries):
        try:
            logger.info(f"Calling OpenAI API ({selected_model}) (Attempt {attempt + 1}/{retries})...")
            response = await client.chat.completions.create(
                model=selected_model,
                messages=[
                    {"role": "system", "content": "You are an expert LLM Judge."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=temperature
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
                    
        except Exception as e:
            logger.warning(f"OpenAI API request failed (Attempt {attempt + 1}): {str(e)}")
            if attempt < retries - 1:
                await asyncio.sleep(2 ** attempt)
            continue
            
    raise OpenAIError(f"Failed to get response from OpenAI after {retries} attempts.")

class OpenAIJudge:
    async def evaluate(self, request: EvalRequest) -> dict:
        from app.metrics.metric_engine import metric_engine
        prompt = metric_engine.build_prompt(request)
        return await evaluate_with_openai(
            prompt=prompt,
            model=request.model,
            api_key=request.api_key,
            temperature=request.temperature
        )

openai_judge = OpenAIJudge()
