"""Rule-based task classifier with ML-ready interface."""
import re
from dataclasses import dataclass
from enum import Enum
from typing import Protocol, runtime_checkable


class TaskType(str, Enum):
    CODING = "coding"
    REASONING = "reasoning"
    WRITING = "writing"
    SUMMARIZATION = "summarization"
    LONG_CONTEXT = "long_context"
    CREATIVE = "creative"
    SIMPLE_QA = "simple_qa"
    ANALYSIS = "analysis"
    CLASSIFICATION = "classification"
    TRANSLATION = "translation"


@dataclass
class ClassificationResult:
    primary_task: TaskType
    secondary_tasks: list[TaskType]
    confidence: float
    complexity_score: float  # 0.0 (simple) to 1.0 (complex)
    requires_long_context: bool
    reasoning: str


@runtime_checkable
class TaskClassifierProtocol(Protocol):
    """ML-ready interface — swap rule-based for an ML model by implementing this."""
    def classify(self, prompt: str) -> ClassificationResult: ...


CODING_PATTERNS = [
    r'\b(code|function|class|implement|debug|fix|refactor|write a|build a|create a)\b',
    r'\b(python|javascript|typescript|java|go|rust|c\+\+|sql|html|css|bash|shell)\b',
    r'\b(algorithm|data structure|api|endpoint|database|async|loop|array|list|dict)\b',
    r'```|def |class |import |const |let |var |fn |func ',
]

REASONING_PATTERNS = [
    r'\b(why|how does|explain|analyze|compare|evaluate|assess|reason|logic|prove)\b',
    r'\b(cause|effect|relationship|correlation|implication|consequence|because)\b',
    r'\b(step by step|think through|break down|walk me through)\b',
]

WRITING_PATTERNS = [
    r'\b(write|draft|compose|essay|article|blog|email|letter|report|document)\b',
    r'\b(paragraph|section|introduction|conclusion|thesis|argument|narrative)\b',
    r'\b(professional|formal|informal|tone|style|voice|audience)\b',
]

SUMMARIZATION_PATTERNS = [
    r'\b(summarize|summary|tldr|brief|overview|key points|highlights|condensed)\b',
    r'\b(main idea|gist|abstract|synopsis|recap|digest)\b',
]

CREATIVE_PATTERNS = [
    r'\b(story|poem|creative|fictional|imagine|fantasy|narrative|character|plot)\b',
    r'\b(metaphor|analogy|brainstorm|ideas|generate|novel|innovative)\b',
]

TRANSLATION_PATTERNS = [
    r'\b(translate|translation|in (french|spanish|german|chinese|japanese|arabic|hindi))\b',
    r'\b(convert to|change to) (english|french|spanish)\b',
]

ANALYSIS_PATTERNS = [
    r'\b(analyze|analysis|evaluate|assess|review|audit|examine|investigate)\b',
    r'\b(pros and cons|advantages|disadvantages|tradeoffs|compare|contrast)\b',
    r'\b(data|metrics|statistics|trends|patterns|insights)\b',
]


def _count_pattern_matches(prompt_lower: str, patterns: list[str]) -> int:
    return sum(1 for p in patterns if re.search(p, prompt_lower))


def _estimate_complexity(prompt: str) -> float:
    score = 0.0
    word_count = len(prompt.split())
    if word_count > 200: score += 0.3
    elif word_count > 100: score += 0.2
    elif word_count > 50: score += 0.1

    multi_part = len(re.findall(r'\b(and|also|additionally|furthermore|moreover)\b', prompt.lower()))
    score += min(0.3, multi_part * 0.1)

    tech_terms = len(re.findall(r'\b(algorithm|architecture|optimization|performance|scalable|distributed|concurrent|async)\b', prompt.lower()))
    score += min(0.2, tech_terms * 0.05)

    questions = prompt.count('?')
    if questions > 2: score += 0.2

    return min(1.0, score)


class RuleBasedClassifier:
    """Default rule-based classifier. Replace with ML model via TaskClassifierProtocol."""

    def classify(self, prompt: str) -> ClassificationResult:
        lower = prompt.lower()
        word_count = len(prompt.split())

        scores = {
            TaskType.CODING: _count_pattern_matches(lower, CODING_PATTERNS),
            TaskType.REASONING: _count_pattern_matches(lower, REASONING_PATTERNS),
            TaskType.WRITING: _count_pattern_matches(lower, WRITING_PATTERNS),
            TaskType.SUMMARIZATION: _count_pattern_matches(lower, SUMMARIZATION_PATTERNS),
            TaskType.CREATIVE: _count_pattern_matches(lower, CREATIVE_PATTERNS),
            TaskType.TRANSLATION: _count_pattern_matches(lower, TRANSLATION_PATTERNS),
            TaskType.ANALYSIS: _count_pattern_matches(lower, ANALYSIS_PATTERNS),
        }

        if word_count < 15 and max(scores.values()) <= 1:
            scores[TaskType.SIMPLE_QA] = 2

        if word_count > 500:
            scores[TaskType.LONG_CONTEXT] = max(scores.get(TaskType.LONG_CONTEXT, 0), 2)

        sorted_tasks = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        primary = sorted_tasks[0][0] if sorted_tasks[0][1] > 0 else TaskType.SIMPLE_QA

        max_score = sorted_tasks[0][1]
        confidence = min(0.95, 0.4 + (max_score * 0.15))

        secondary = [t for t, s in sorted_tasks[1:4] if s > 0]
        complexity = _estimate_complexity(prompt)
        requires_long = word_count > 300 or TaskType.LONG_CONTEXT in secondary

        reasons = {
            TaskType.CODING: "Contains programming keywords/syntax",
            TaskType.REASONING: "Requires logical analysis or explanation",
            TaskType.WRITING: "Writing/drafting content requested",
            TaskType.SUMMARIZATION: "Summary or condensed output requested",
            TaskType.CREATIVE: "Creative/generative task",
            TaskType.TRANSLATION: "Language translation required",
            TaskType.ANALYSIS: "Analytical evaluation required",
            TaskType.SIMPLE_QA: "Short factual query",
            TaskType.LONG_CONTEXT: "Large input context detected",
        }

        return ClassificationResult(
            primary_task=primary,
            secondary_tasks=secondary,
            confidence=confidence,
            complexity_score=complexity,
            requires_long_context=requires_long,
            reasoning=reasons.get(primary, "General task"),
        )
