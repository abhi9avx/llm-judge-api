from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Literal

class EvalRequest(BaseModel):
    input: str = Field(..., description="The original prompt or input text")
    actual_output: str = Field(..., description="The LLM generated output to evaluate")
    expected_output: Optional[str] = Field(None, description="Gold standard or reference answer")
    retrieval_context: Optional[List[str]] = Field(None, description="Additional context or retrieved documents")
    metrics: List[str] = Field(..., description="List of metrics to evaluate")
    thresholds: Optional[Dict[str, float]] = Field(None, description="Score thresholds for PASS/FAIL status")
    
    # Optional parameters for the evaluation model
    provider: Literal["openai", "gemini"] = Field("openai", description="The LLM provider to use as judge")
    model: Optional[str] = Field(None, description="Override the default model")
    api_key: Optional[str] = Field(None, description="Provide an API key for this specific request")
    temperature: float = Field(0.0, description="Temperature for the judge model, default is 0.0 for deterministic results")

    @validator('metrics')
    def validate_metrics(cls, v):
        if not v:
            raise ValueError('Metrics list cannot be empty')
        return v

class EvalResponse(BaseModel):
    status: Literal["PASS", "FAIL"]
    metrics: Dict[str, float]
    reason: str
    raw_judge_output: str
