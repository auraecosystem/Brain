"""Transparent heuristic analysis; this is not a trained language model."""

from dataclasses import dataclass
import re
from typing import Protocol


@dataclass(frozen=True)
class AnalysisResult:
    input_text: str
    intent: str
    keywords: tuple[str, ...]


class Reasoner(Protocol):
    def analyze(self, text: str) -> AnalysisResult:
        """Analyze input and return a structured result."""


class RuleBasedReasoner:
    """Minimal, deterministic intent and keyword heuristic."""

    _command_verbs = {
        "analyze", "build", "compare", "create", "explain", "find",
        "implement", "list", "review", "show", "summarize", "test", "write",
    }
    _stop_words = {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "how", "i", "in", "is", "it", "of", "on", "or", "should", "the",
        "to", "what", "when", "where", "which", "who", "why", "with",
    }

    def analyze(self, text: str) -> AnalysisResult:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("input text must be a non-empty string")

        normalized = text.strip()
        words = re.findall(r"[A-Za-z0-9_]+", normalized.lower())
        if normalized.endswith("?"):
            intent = "question"
        elif words and words[0] in self._command_verbs:
            intent = "instruction"
        else:
            intent = "statement"

        keywords = tuple(
            word for word in words
            if word not in self._stop_words and len(word) > 1
        )
        return AnalysisResult(
            input_text=normalized,
            intent=intent,
            keywords=keywords,
        )
