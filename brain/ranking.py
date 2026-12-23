"""Configurable, deterministic provisional LMLM Berry ranking.

This is a transparent baseline, not a recovered or canonical Berry algorithm.
Model adapters may supply semantic scores without becoming core dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import re
from typing import Iterable


@dataclass(frozen=True)
class RankingWeights:
    semantic: float = 0.35
    lexical: float = 0.25
    recency: float = 0.15
    memory: float = 0.15
    quality: float = 0.10

    def __post_init__(self) -> None:
        values = (self.semantic, self.lexical, self.recency, self.memory, self.quality)
        if any(
            isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or value < 0
            for value in values
        ):
            raise ValueError("ranking weights must be finite, numeric, and non-negative")
        if sum(values) <= 0:
            raise ValueError("at least one ranking weight must be positive")


@dataclass(frozen=True)
class RankingCandidate:
    candidate_id: str
    text: str
    semantic_score: float | None = None
    recency_score: float | None = None
    memory_score: float | None = None
    quality_score: float | None = None


@dataclass(frozen=True)
class RankedCandidate:
    candidate: RankingCandidate
    score: float
    feature_scores: tuple[tuple[str, float], ...]
    effective_weights: tuple[tuple[str, float], ...]


class LMLMBerryRanker:
    """Weighted hybrid ranker with explicit, inspectable feature contributions.

    Each supplied feature score must be in [0, 1]. Lexical relevance is
    query-token coverage. Optional feature weights are globally renormalized
    over signals supplied by at least one candidate in the ranking batch.
    A missing candidate-level signal contributes zero, preserving comparable
    score scales across candidates.
    """

    _token_pattern = re.compile(r"[A-Za-z0-9_]+")

    def __init__(self, weights: RankingWeights | None = None) -> None:
        self.weights = weights or RankingWeights()

    @classmethod
    def _tokens(cls, text: str) -> set[str]:
        return set(cls._token_pattern.findall(text.casefold()))

    @staticmethod
    def _validate_score(name: str, value: float | None) -> float | None:
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a number in [0, 1] or None")
        value = float(value)
        if not math.isfinite(value) or not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be a finite number in [0, 1]")
        return value

    def rank(
        self, query: str, candidates: Iterable[RankingCandidate]
    ) -> list[RankedCandidate]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be a non-empty string")

        query_tokens = self._tokens(query)
        if not query_tokens:
            raise ValueError("query must contain at least one alphanumeric token")

        items = list(candidates)
        seen_ids: set[str] = set()
        feature_rows: list[tuple[int, RankingCandidate, dict[str, float | None]]] = []

        configured = {
            "semantic": self.weights.semantic,
            "lexical": self.weights.lexical,
            "recency": self.weights.recency,
            "memory": self.weights.memory,
            "quality": self.weights.quality,
        }

        for index, candidate in enumerate(items):
            if not isinstance(candidate, RankingCandidate):
                raise TypeError("candidates must contain RankingCandidate objects")
            if not isinstance(candidate.candidate_id, str) or not candidate.candidate_id.strip():
                raise ValueError("candidate_id must be a non-empty string")
            if candidate.candidate_id in seen_ids:
                raise ValueError(f"duplicate candidate_id: {candidate.candidate_id}")
            seen_ids.add(candidate.candidate_id)
            if not isinstance(candidate.text, str) or not candidate.text.strip():
                raise ValueError("candidate text must be a non-empty string")

            candidate_tokens = self._tokens(candidate.text)
            lexical = len(query_tokens & candidate_tokens) / len(query_tokens)
            features = {
                "semantic": self._validate_score("semantic_score", candidate.semantic_score),
                "lexical": lexical,
                "recency": self._validate_score("recency_score", candidate.recency_score),
                "memory": self._validate_score("memory_score", candidate.memory_score),
                "quality": self._validate_score("quality_score", candidate.quality_score),
            }
            feature_rows.append((index, candidate, features))

        if not feature_rows:
            return []

        active = {
            name for name, weight in configured.items()
            if weight > 0 and (
                name == "lexical"
                or any(features[name] is not None for _, _, features in feature_rows)
            )
        }
        denominator = sum(configured[name] for name in active)
        if denominator <= 0:
            raise ValueError("no positively weighted ranking features are available")
        effective = {name: configured[name] / denominator for name in configured if name in active}

        ranked: list[tuple[int, RankedCandidate]] = []
        for index, candidate, features in feature_rows:
            observed = {
                name: value for name, value in features.items()
                if name in active and value is not None
            }
            score = sum(
                (features[name] or 0.0) * effective[name]
                for name in active
            )
            ranked.append((index, RankedCandidate(
                candidate=candidate,
                score=score,
                feature_scores=tuple(observed.items()),
                effective_weights=tuple(effective.items()),
            )))

        ranked.sort(key=lambda pair: (-pair[1].score, pair[0]))
        return [result for _, result in ranked]
