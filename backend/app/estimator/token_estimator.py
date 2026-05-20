"""Token usage estimator."""
import math
import re
from dataclasses import dataclass
from typing import Optional

try:
    import tiktoken
    _enc = tiktoken.get_encoding("cl100k_base")
    def _count_tokens(text: str) -> int:
        return len(_enc.encode(text))
except Exception:
    def _count_tokens(text: str) -> int:
        # Rough fallback: ~4 chars per token
        return max(1, len(text) // 4)


@dataclass
class TokenEstimate:
    input_tokens_low: int
    input_tokens_high: int
    output_tokens_low: int
    output_tokens_high: int

    @property
    def total_low(self) -> int:
        return self.input_tokens_low + self.output_tokens_low

    @property
    def total_high(self) -> int:
        return self.input_tokens_high + self.output_tokens_high

    @property
    def total_mid(self) -> int:
        return (self.total_low + self.total_high) // 2


OUTPUT_MULTIPLIERS = {
    "coding": (0.5, 3.0),
    "reasoning": (0.8, 2.5),
    "writing": (1.5, 4.0),
    "summarization": (0.1, 0.4),
    "long_context": (0.2, 0.8),
    "creative": (1.5, 5.0),
    "simple_qa": (0.2, 0.8),
    "analysis": (0.8, 2.5),
    "classification": (0.05, 0.2),
    "translation": (0.8, 1.2),
}


def estimate_tokens(prompt: str, task_type: str, complexity_score: float = 0.5) -> TokenEstimate:
    input_tokens = _count_tokens(prompt)
    input_low = max(1, int(input_tokens * 0.95))
    input_high = int(input_tokens * 1.05)

    low_mult, high_mult = OUTPUT_MULTIPLIERS.get(task_type, (0.5, 2.0))

    # Complexity scales output
    complexity_factor = 1.0 + (complexity_score * 0.8)

    output_low = max(10, int(input_tokens * low_mult * complexity_factor))
    output_high = int(input_tokens * high_mult * complexity_factor)

    # Minimum sensible outputs
    output_low = max(output_low, 20)
    output_high = max(output_high, output_low * 2)

    return TokenEstimate(
        input_tokens_low=input_low,
        input_tokens_high=input_high,
        output_tokens_low=output_low,
        output_tokens_high=output_high,
    )
