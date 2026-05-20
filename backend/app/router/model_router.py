"""Core model routing logic."""
from dataclasses import dataclass
from typing import Optional
import yaml
import os

from .task_classifier import ClassificationResult, TaskType
from ..estimator.token_estimator import TokenEstimate
from ..pricing.pricing_engine import CostEstimate, calculate_cost


CONFIG_DIR = os.path.join(os.path.dirname(__file__), "..", "config")


def _load_yaml(filename: str) -> dict:
    with open(os.path.join(CONFIG_DIR, filename)) as f:
        return yaml.safe_load(f)


@dataclass
class ModelRecommendation:
    model_id: str
    display_name: str
    provider: str
    family: str
    reason: str
    quality_tier: int
    speed: str
    cost_estimate: CostEstimate
    strengths: list[str]
    context_window: int


@dataclass
class RouterResult:
    primary: ModelRecommendation
    cheaper_alternative: Optional[ModelRecommendation]
    best_quality_alternative: Optional[ModelRecommendation]
    token_estimate: TokenEstimate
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


TASK_QUALITY_REQUIREMENTS = {
    TaskType.CODING: 2,
    TaskType.REASONING: 2,
    TaskType.WRITING: 2,
    TaskType.SUMMARIZATION: 1,
    TaskType.LONG_CONTEXT: 1,
    TaskType.CREATIVE: 2,
    TaskType.SIMPLE_QA: 1,
    TaskType.ANALYSIS: 2,
    TaskType.CLASSIFICATION: 1,
    TaskType.TRANSLATION: 1,
}

TASK_SPEED_PRIORITY = {
    TaskType.SIMPLE_QA: True,
    TaskType.CLASSIFICATION: True,
    TaskType.SUMMARIZATION: True,
    TaskType.LONG_CONTEXT: False,
    TaskType.CODING: False,
    TaskType.REASONING: False,
}


def _score_model(model_id: str, model: dict, classification: ClassificationResult, plan: dict) -> float:
    score = 0.0
    task = classification.primary_task

    required_quality = TASK_QUALITY_REQUIREMENTS.get(task, 1)
    if classification.complexity_score > 0.7:
        required_quality = min(3, required_quality + 1)

    max_quality = max(plan.get("allowed_quality_tiers", [1]))
    effective_quality = min(required_quality, max_quality)

    quality_diff = abs(model["quality_tier"] - effective_quality)
    score -= quality_diff * 3

    task_strengths = model.get("strengths", [])
    if task.value in task_strengths:
        score += 3
    for st in classification.secondary_tasks[:2]:
        if st.value in task_strengths:
            score += 1

    speed_priority = TASK_SPEED_PRIORITY.get(task, False)
    speed_scores = {"very_fast": 3, "fast": 2, "medium": 1, "slow": 0}
    if speed_priority:
        score += speed_scores.get(model.get("speed", "medium"), 1)

    if classification.requires_long_context:
        ctx = model.get("context_window", 0)
        if ctx >= 1_000_000: score += 2
        elif ctx >= 200_000: score += 1

    return score


def route(
    classification: ClassificationResult,
    token_estimate: TokenEstimate,
    plan_tier: str = "free",
    tokens_used_this_month: int = 0,
) -> RouterResult:
    models_config = _load_yaml("models.yaml")["models"]
    plans_config = _load_yaml("plans.yaml")["plans"]

    plan = plans_config.get(plan_tier, plans_config["free"])
    allowed_tiers = set(plan.get("allowed_quality_tiers", [1]))

    available = {
        mid: m for mid, m in models_config.items()
        if m["quality_tier"] in allowed_tiers
    }

    scored = sorted(
        available.items(),
        key=lambda x: _score_model(x[0], x[1], classification, plan),
        reverse=True,
    )

    def make_recommendation(model_id: str, model: dict, reason: str) -> ModelRecommendation:
        cost = calculate_cost(token_estimate, model["input_cost_per_1m"], model["output_cost_per_1m"])
        return ModelRecommendation(
            model_id=model_id,
            display_name=model["display_name"],
            provider=model["provider"],
            family=model["family"],
            reason=reason,
            quality_tier=model["quality_tier"],
            speed=model["speed"],
            cost_estimate=cost,
            strengths=model.get("strengths", []),
            context_window=model.get("context_window", 0),
        )

    primary_id, primary_model = scored[0]
    primary_reason = _build_reason(primary_id, primary_model, classification, plan_tier)
    primary_rec = make_recommendation(primary_id, primary_model, primary_reason)

    # Cheaper: lowest cost among available, not same as primary
    by_cost = sorted(available.items(), key=lambda x: x[1]["input_cost_per_1m"] + x[1]["output_cost_per_1m"])
    cheaper = next(
        (make_recommendation(mid, m, "Most cost-efficient option") for mid, m in by_cost if mid != primary_id),
        None
    )

    # Best quality: highest tier available, not same as primary
    by_quality = sorted(available.items(), key=lambda x: x[1]["quality_tier"], reverse=True)
    best_quality = next(
        (make_recommendation(mid, m, "Highest quality in your plan") for mid, m in by_quality if mid != primary_id),
        None
    )

    # Budget calculations
    token_limit = plan.get("monthly_token_limit", 1_000_000)
    cost_limit = plan.get("monthly_cost_limit", 0)
    tokens_remaining = max(0, token_limit - tokens_used_this_month)

    primary_cost = primary_rec.cost_estimate.cost_mid
    budget_remaining = max(0.0, cost_limit - (tokens_used_this_month / token_limit * cost_limit)) if cost_limit > 0 else float('inf')

    within_budget = tokens_remaining >= token_estimate.total_mid

    return RouterResult(
        primary=primary_rec,
        cheaper_alternative=cheaper if cheaper and cheaper.model_id != primary_id else None,
        best_quality_alternative=best_quality if best_quality and best_quality.model_id != primary_id else None,
        token_estimate=token_estimate,
        task_type=classification.primary_task.value,
        secondary_tasks=[t.value for t in classification.secondary_tasks],
        classification_confidence=classification.confidence,
        complexity_score=classification.complexity_score,
        classification_reasoning=classification.reasoning,
        plan_tier=plan_tier,
        tokens_used_this_month=tokens_used_this_month,
        tokens_remaining=tokens_remaining,
        budget_remaining=budget_remaining if cost_limit > 0 else -1,
        budget_total=cost_limit,
        within_budget=within_budget,
    )


def _build_reason(model_id: str, model: dict, classification: ClassificationResult, plan: str) -> str:
    task = classification.primary_task.value
    reasons = []

    if task in model.get("strengths", []):
        reasons.append(f"optimized for {task}")

    if classification.complexity_score > 0.6 and model["quality_tier"] >= 2:
        reasons.append("handles complex tasks well")

    speed = model.get("speed", "medium")
    if speed in ("fast", "very_fast") and task in ("simple_qa", "summarization", "classification"):
        reasons.append("fast response time")

    reasons.append(f"best balance of quality and cost for your {plan} plan")

    return "; ".join(reasons[:2]).capitalize() + "."
