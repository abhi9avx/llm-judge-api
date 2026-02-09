import time
from app.schemas.eval_schema import EvalRequest, EvalResponse
from app.services.gemini_judge import gemini_judge
from app.services.openai_judge import openai_judge
from app.metrics.metric_engine import metric_engine
from app.utils.logger import logger
from app.core.config import settings
import json

class EvaluatorService:
    async def evaluate(self, test_case: EvalRequest) -> EvalResponse:
        """
        Main evaluation workflow with multi-provider support.
        """
        start_time = time.time()
        
        # Select Judge
        provider = test_case.provider or settings.DEFAULT_JUDGE
        judge = openai_judge if provider == "openai" else gemini_judge
        
        logger.info(f"Starting evaluation using {provider.upper()} for input: {test_case.input[:50]}...")
        
        try:
            # 1. Call selected judge
            judge_output = await judge.evaluate(test_case)
            
            # 2. Extract and validate scores
            metrics_scores = metric_engine.process_judge_output(judge_output)
            
            # 3. Determine PASS/FAIL based on thresholds
            status = metric_engine.determine_status(
                metrics_scores, 
                test_case.thresholds or {}
            )
            
            duration = time.time() - start_time
            logger.info(f"Evaluation finished in {duration:.2f}s with status: {status}")
            
            # Extract combined reasoning from the judge output
            metrics_data = judge_output.get("metrics", {})
            detailed_reasons = []
            if isinstance(metrics_data, dict):
                for m_name, m_data in metrics_data.items():
                    if isinstance(m_data, dict) and "reasoning" in m_data:
                        detailed_reasons.append(f"{m_name}: {m_data['reasoning']}")
            
            overall_reason = " | ".join(detailed_reasons) if detailed_reasons else judge_output.get("reason", "Evaluation completed.")

            return EvalResponse(
                status=status,
                metrics=metrics_scores,
                reason=overall_reason,
                raw_judge_output=json.dumps(judge_output) if isinstance(judge_output, dict) else str(judge_output)
            )
            
        except Exception as e:
            duration = time.time() - start_time
            logger.error(f"Evaluation failed after {duration:.2f}s: {str(e)}")
            raise e

evaluator_service = EvaluatorService()
