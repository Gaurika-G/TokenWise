"""TokenWise FastAPI backend."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import os

from .router.task_classifier import RuleBasedClassifier
from .estimator.token_estimator import estimate_tokens
from .router.model_router import route


app = FastAPI(title="TokenWise API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

classifier = RuleBasedClassifier()


class AnalyzeRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=100000)
    plan_tier: str = Field(default="free", pattern="^(free|pro|enterprise)$")
    tokens_used_this_month: int = Field(default=0, ge=0)


class TokenEstimateOut(BaseModel):
    input_tokens_low: int
    input_tokens_high: int
    output_tokens_low: int
    output_tokens_high: int
    total_low: int
    total_high: int
    total_mid: int


class CostEstimateOut(BaseModel):
    cost_low: float
    cost_mid: float
    cost_high: float
    display_low: str
    display_mid: str
    display_high: str


class ModelRecommendationOut(BaseModel):
    model_config = {"protected_namespaces": ()}
    model_id: str
    display_name: str
    provider: str
    family: str
    reason: str
    quality_tier: int
    speed: str
    cost_estimate: CostEstimateOut
    strengths: list[str]
    context_window: int


class AnalyzeResponse(BaseModel):
    primary: ModelRecommendationOut
    cheaper_alternative: Optional[ModelRecommendationOut]
    best_quality_alternative: Optional[ModelRecommendationOut]
    token_estimate: TokenEstimateOut
    task_type: str
    secondary_tasks: list[str]
    classification_confidence: float
    complexity_score: float
    classification_reasoning: str
    plan_tier: str
    tokens_used_this_month: int
    tokens_remaining: int
    budget_remaining: float
    budget_total: float
    within_budget: bool


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_prompt(req: AnalyzeRequest):
    classification = classifier.classify(req.prompt)
    token_est = estimate_tokens(req.prompt, classification.primary_task.value, classification.complexity_score)
    result = route(classification, token_est, req.plan_tier, req.tokens_used_this_month)

    def model_out(rec):
        if rec is None:
            return None
        return ModelRecommendationOut(
            model_id=rec.model_id,
            display_name=rec.display_name,
            provider=rec.provider,
            family=rec.family,
            reason=rec.reason,
            quality_tier=rec.quality_tier,
            speed=rec.speed,
            cost_estimate=CostEstimateOut(
                cost_low=rec.cost_estimate.cost_low,
                cost_mid=rec.cost_estimate.cost_mid,
                cost_high=rec.cost_estimate.cost_high,
                display_low=rec.cost_estimate.display_low,
                display_mid=rec.cost_estimate.display_mid,
                display_high=rec.cost_estimate.display_high,
            ),
            strengths=rec.strengths,
            context_window=rec.context_window,
        )

    te = result.token_estimate
    return AnalyzeResponse(
        primary=model_out(result.primary),
        cheaper_alternative=model_out(result.cheaper_alternative),
        best_quality_alternative=model_out(result.best_quality_alternative),
        token_estimate=TokenEstimateOut(
            input_tokens_low=te.input_tokens_low,
            input_tokens_high=te.input_tokens_high,
            output_tokens_low=te.output_tokens_low,
            output_tokens_high=te.output_tokens_high,
            total_low=te.total_low,
            total_high=te.total_high,
            total_mid=te.total_mid,
        ),
        task_type=result.task_type,
        secondary_tasks=result.secondary_tasks,
        classification_confidence=result.classification_confidence,
        complexity_score=result.complexity_score,
        classification_reasoning=result.classification_reasoning,
        plan_tier=result.plan_tier,
        tokens_used_this_month=result.tokens_used_this_month,
        tokens_remaining=result.tokens_remaining,
        budget_remaining=result.budget_remaining,
        budget_total=result.budget_total,
        within_budget=result.within_budget,
    )


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "TokenWise API"}


@app.get("/api/plans")
async def get_plans():
    import yaml
    config_dir = os.path.join(os.path.dirname(__file__), "config")
    with open(os.path.join(config_dir, "plans.yaml")) as f:
        return yaml.safe_load(f)


@app.get("/api/models")
async def get_models():
    import yaml
    config_dir = os.path.join(os.path.dirname(__file__), "config")
    with open(os.path.join(config_dir, "models.yaml")) as f:
        return yaml.safe_load(f)
