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

- `BrainCore` validates the boundary by delegating input analysis and explicit memory operations.
- `RuleBasedReasoner` performs deterministic intent classification and keyword extraction.
- `LocalMemory` stores values in process memory behind a re-entrant lock.

## Explicit limitations

The rule-based adapter does not generate answers, perform semantic inference, or learn model weights. Memory is not persisted and is not shared between processes. There is no HTTP server, database, background worker, or model runtime in this baseline.

## Extension contracts

A future reasoner can implement the `Reasoner.analyze(text)` protocol. Persistent memory should be introduced behind a separately tested storage interface. Keep these changes local to this repository and make data retention explicit.
