# Brain Core Architecture

## Implemented baseline

```text
Caller
  |
  v
BrainCore
  |---------------------|
  v                     v
Reasoner adapter     LocalMemory
  |                     |
  v                     v
AnalysisResult       In-process state
```

- `BrainCore` delegates analysis and explicit memory operations.
- `RuleBasedReasoner` applies ordered lexical rules for question, imperative instruction, or statement classification.
- The analysis result includes a deterministic `rules_fired` trace and stable, de-duplicated keyword extraction.
- `LocalMemory` stores values in process memory behind a re-entrant lock.

## Reasoning contract

The current reasoning pipeline is deliberately transparent:

1. Validate non-empty text input.
2. Normalize by trimming surrounding whitespace and extracting lexical tokens.
3. Classify intent using question and imperative rules, with a statement fallback.
4. Extract unique keywords while preserving first-occurrence order.
5. Return the original normalized input, intent, keywords, and rule trace.

The trace identifies which heuristic rule fired. It is not a confidence score, proof, semantic explanation, or evidence of learned reasoning.

## Explicit limitations

The rule-based adapter does not generate answers, perform semantic inference, maintain beliefs, plan actions, or learn model weights. Keyword extraction is lexical rather than semantic. Memory is process-local and not persisted or shared between processes. There is no HTTP server, database, background worker, or model runtime.

## Extension contracts

A future reasoner can implement the `Reasoner.analyze(text)` protocol. More advanced reasoning should be introduced as independently testable stages with explicit inputs, outputs, and trace semantics. Persistent memory should remain behind a separately tested storage interface. Keep changes local to this repository and make data retention explicit.
