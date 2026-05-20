"""Cost calculation engine."""
from dataclasses import dataclass
from typing import Optional

from ..estimator.token_estimator import TokenEstimate


@dataclass
class CostEstimate:
    cost_low: float
    cost_mid: float
    cost_high: float
    currency: str = "USD"

    def format(self, value: float) -> str:
        if value < 0.001:
            return f"< $0.001"
        elif value < 0.01:
            return f"${value:.4f}"
        elif value < 1.0:
            return f"${value:.3f}"
        else:
            return f"${value:.2f}"

    @property
    def display_low(self) -> str: return self.format(self.cost_low)
    @property
    def display_mid(self) -> str: return self.format(self.cost_mid)
    @property
    def display_high(self) -> str: return self.format(self.cost_high)


def calculate_cost(
    token_estimate: TokenEstimate,
    input_cost_per_1m: float,
    output_cost_per_1m: float,
) -> CostEstimate:
    def _cost(input_t: int, output_t: int) -> float:
        return (input_t * input_cost_per_1m + output_t * output_cost_per_1m) / 1_000_000

    low = _cost(token_estimate.input_tokens_low, token_estimate.output_tokens_low)
    mid = _cost(
        (token_estimate.input_tokens_low + token_estimate.input_tokens_high) // 2,
        (token_estimate.output_tokens_low + token_estimate.output_tokens_high) // 2,
    )
    high = _cost(token_estimate.input_tokens_high, token_estimate.output_tokens_high)

    return CostEstimate(cost_low=low, cost_mid=mid, cost_high=high)
