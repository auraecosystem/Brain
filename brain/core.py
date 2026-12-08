"""Orchestration entry point for Brain."""

from typing import Any

from .memory import LocalMemory
from .reasoning import AnalysisResult, Reasoner, RuleBasedReasoner


class BrainCore:
    """Coordinate a reasoning adapter and explicit local memory operations."""

    def __init__(
        self,
        reasoner: Reasoner | None = None,
        memory: LocalMemory | None = None,
    ) -> None:
        self.reasoner = reasoner or RuleBasedReasoner()
        self.memory = memory or LocalMemory()

    def think(self, prompt: str) -> AnalysisResult:
        """Return structured heuristic analysis; does not generate an answer."""
        return self.reasoner.analyze(prompt)

    def remember(self, key: str, value: Any) -> None:
        self.memory.remember(key, value)

    def recall(self, key: str, default: Any = None) -> Any:
        return self.memory.recall(key, default)

    def forget(self, key: str) -> bool:
        return self.memory.forget(key)
