# Brain API Reference

## BrainCore

- BrainCore(reasoner=None, memory=None, ranker=None): create the coordinator with default local implementations.
- think(prompt: str) -> AnalysisResult: return heuristic input analysis. This does not generate a natural-language answer.
- rank_candidates(query: str, candidates: Iterable[RankingCandidate]) -> list[RankedCandidate]: rank candidate records with the configured Berry ranker.
- remember(key: str, value: Any) -> None: store a value in process memory.
- recall(key: str, default=None) -> Any: retrieve a value or return the default.
- forget(key: str) -> bool: remove a value and report whether it existed.

## LMLMBerryRanker

- LMLMBerryRanker(weights=None): create a ranker using default or custom RankingWeights.
- rank(query, candidates): return candidates in descending score order. Ties preserve input order.
- Optional feature weights are normalized once for the complete candidate batch. Missing candidate-level scores contribute zero.

## RankingCandidate

Immutable input record:
- candidate_id: unique, non-empty identifier.
- text: non-empty text used for lexical relevance.
- semantic_score: optional caller-supplied semantic score in [0, 1].
- recency_score: optional caller-supplied recency score in [0, 1].
- memory_score: optional caller-supplied memory relevance score in [0, 1].
- quality_score: optional caller-supplied quality score in [0, 1].

## RankingWeights

Default weights are semantic 0.35, lexical 0.25, recency 0.15, memory 0.15, and quality 0.10. All weights must be finite and non-negative, and at least one must be positive.

## RankedCandidate

Immutable output record:
- candidate: original candidate record.
- score: weighted score in [0, 1].
- feature_scores: observed feature values used for this candidate.
- effective_weights: shared normalized weights used for the batch.

## AnalysisResult

Immutable result with:
- input_text: trimmed original input.
- intent: question, instruction, or statement.
- keywords: ordered tuple of extracted terms.
- rules_fired: deterministic heuristic trace.

## LocalMemory

Thread-safe in-process key/value operations:
- remember
- recall
- contains
- forget
- snapshot

Keys must be non-empty strings. The snapshot is shallow. Memory is volatile and must not be used for secrets.

## Model boundary

The ranker accepts externally computed semantic scores. This repository does not currently bundle BERT-Large inference, LoRA adapters, or model training. The provisional Berry formula must not be treated as the canonical LMLM Berry specification.
