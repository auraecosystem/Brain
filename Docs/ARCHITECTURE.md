# Brain Core Architecture

## Implemented baseline

~~~text
Caller
  |
  v
BrainCore
  |-------------------|------------------|
  v                   v                  v
Reasoner           Berry Ranker       LocalMemory
  |                   |
  v                   v
AnalysisResult     RankedCandidates
~~~

- BrainCore delegates analysis, candidate ranking, and explicit memory operations.
- RuleBasedReasoner applies ordered lexical rules for question, imperative instruction, or statement classification.
- The analysis result includes a deterministic rules_fired trace and stable, de-duplicated keyword extraction.
- LMLMBerryRanker combines lexical relevance with optional caller-supplied semantic, recency, memory, and quality scores.
- LocalMemory stores values in process memory behind a re-entrant lock.

## Provisional Berry ranking contract

The current implementation is an engineering baseline, not a recovered canonical LMLM Berry algorithm.

Default configured weights:

| Feature | Weight |
|---|---:|
| Semantic | 0.35 |
| Lexical | 0.25 |
| Recency | 0.15 |
| Memory | 0.15 |
| Quality | 0.10 |

Lexical relevance is query-token coverage: the number of unique query tokens present in the candidate text divided by the number of unique query tokens. Optional feature scores are caller-supplied values in [0, 1].

The ranker determines which optional features are present anywhere in the candidate batch, then renormalizes configured weights once for the batch. A missing candidate-level feature contributes zero; all candidates therefore use the same effective weights and comparable score scales. The output includes observed feature scores and effective weights. Sorting is descending by score and stable for ties.

The implementation rejects invalid scores, empty query/candidate text, and duplicate candidate IDs. A semantic model can supply semantic_score, but the ranker does not load or train BERT-Large or LoRA. Model inference belongs behind an optional adapter so the baseline remains dependency-free.

## Reasoning contract

The current reasoning pipeline is deliberately transparent:

1. Validate non-empty text input.
2. Normalize by trimming surrounding whitespace and extracting lexical tokens.
3. Classify intent using question and imperative rules, with a statement fallback.
4. Extract unique keywords while preserving first-occurrence order.
5. Return the original normalized input, intent, keywords, and rule trace.

The trace identifies which heuristic rule fired. It is not a confidence score, proof, semantic explanation, or evidence of learned reasoning.

## Explicit limitations

The rule-based adapter does not generate answers, perform semantic inference, maintain beliefs, plan actions, or learn model weights. Keyword extraction is lexical rather than semantic. Memory is process-local and not persisted or shared between processes. There is no HTTP server, database, background worker, or bundled model runtime.

## Extension contracts

A future reasoner can implement the Reasoner.analyze(text) protocol. A semantic encoder can supply normalized similarity scores to the Berry ranker without changing its core. More advanced reasoning should be introduced as independently testable stages with explicit inputs, outputs, and trace semantics. Persistent memory should remain behind a separately tested storage interface. Keep changes local to this repository and make data retention explicit.
