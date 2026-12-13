"""Transparent, deterministic heuristic analysis (not a trained language model)."""

from dataclasses import dataclass
import re
from typing import Protocol


@dataclass(frozen=True)
class AnalysisResult:
    input_text: str
    intent: str
    keywords: tuple[str, ...]
    rules_fired: tuple[str, ...] = ()


class Reasoner(Protocol):
    def analyze(self, text: str) -> AnalysisResult:
        """Analyze input and return a structured result."""


class RuleBasedReasoner:
    """Explainable lexical baseline with ordered, deterministic rules."""

    _command_verbs = {
        "analyze", "build", "compare", "create", "debug", "design", "explain",
        "find", "implement", "inspect", "list", "review", "show", "summarize",
        "test", "write",
    }
    _question_starts = {
        "am", "are", "can", "could", "did", "do", "does", "how", "is",
        "may", "might", "should", "was", "were", "what", "when", "where",
        "which", "who", "why", "will", "would",
    }
    _polite_prefixes = {"please", "kindly"}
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
        rules_fired = []

        if normalized.endswith("?") or (words and words[0] in self._question_starts):
            intent = "question"
            rules_fired.append("question.detected")
        else:
            command_words = words
            while command_words and command_words[0] in self._polite_prefixes:
                command_words = command_words[1:]
            if command_words and command_words[0] in self._command_verbs:
                intent = "instruction"
                rules_fired.append("instruction.imperative")
            else:
                intent = "statement"
                rules_fired.append("statement.fallback")

        keywords = tuple(dict.fromkeys(
            word for word in words
            if word not in self._stop_words and len(word) > 1
        ))
        if keywords:
            rules_fired.append("keywords.extracted")

        return AnalysisResult(
            input_text=normalized,
            intent=intent,
            keywords=keywords,
            rules_fired=tuple(rules_fired),
        )
