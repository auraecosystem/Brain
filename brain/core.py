"""Orchestration entry point for Brain."""

from typing import Any, Iterable

from .memory import LocalMemory
from .reasoning import AnalysisResult, Reasoner, RuleBasedReasoner
from .ranking import LMLMBerryRanker, RankedCandidate, RankingCandidate


class BrainCore:
    """Coordinate reasoning, ranking, and explicit local memory operations."""

    def __init__(
        self,
        reasoner: Reasoner | None = None,
        memory: LocalMemory | None = None,
        ranker: LMLMBerryRanker | None = None,
    ) -> None:
        self.reasoner = reasoner or RuleBasedReasoner()
        self.memory = memory or LocalMemory()
        self.ranker = ranker or LMLMBerryRanker()

    def think(self, prompt: str) -> AnalysisResult:
        """Return structured heuristic analysis; does not generate an answer."""
        return self.reasoner.analyze(prompt)

    def rank_candidates(
        self, query: str, candidates: Iterable[RankingCandidate]
    ) -> list[RankedCandidate]:
        """Rank candidates with the provisional, configurable Berry baseline."""
        return self.ranker.rank(query, candidates)

    def remember(self, key: str, value: Any) -> None:
        self.memory.remember(key, value)

    def recall(self, key: str, default: Any = None) -> Any:
        return self.memory.recall(key, default)

    def forget(self, key: str) -> bool:
        return self.memory.forget(key)
