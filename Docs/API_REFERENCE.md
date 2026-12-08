# Brain API Reference

## `BrainCore`

- `BrainCore(reasoner=None, memory=None)`: create the coordinator with default local implementations.
- `think(prompt: str) -> AnalysisResult`: return heuristic input analysis. This does not generate a natural-language answer.
- `remember(key: str, value: Any) -> None`: store a value in process memory.
- `recall(key: str, default=None) -> Any`: retrieve a value or return the default.
- `forget(key: str) -> bool`: remove a value and report whether it existed.

## `AnalysisResult`

Immutable result with:
- `input_text`: trimmed original input.
- `intent`: `question`, `instruction`, or `statement`.
- `keywords`: ordered tuple of extracted terms.

## `LocalMemory`

Thread-safe in-process key/value operations:
- `remember`
- `recall`
- `contains`
- `forget`
- `snapshot`

Keys must be non-empty strings. The snapshot is shallow. Memory is volatile and must not be used for secrets.
