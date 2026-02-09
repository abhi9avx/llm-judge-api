from fastapi import APIRouter, HTTPException, Depends
from app.schemas.eval_schema import EvalRequest, EvalResponse
from app.services.evaluator import evaluator_service, EvaluatorService
from app.utils.logger import logger

router = APIRouter()

@router.post("/evaluate", response_model=EvalResponse)
async def evaluate_output(
    request: EvalRequest,
    service: EvaluatorService = Depends(lambda: evaluator_service)
):
    try:
        return await service.evaluate(request)
    except Exception as e:
        logger.error(f"API Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal Server Error during evaluation")

@router.get("/health")
async def health_check():
    return {"status": "healthy"}
