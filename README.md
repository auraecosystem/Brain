# Brain

Brain is an independent, local-first cognitive-processing project. Its initial implementation establishes a small, testable core for input analysis and explicit memory operations.

## Current scope

The first baseline deliberately uses only the Python standard library:

- **BrainCore:** coordinates input validation, lightweight intent classification, keyword extraction, and memory access.
- **LocalMemory:** thread-safe in-process key/value memory with explicit remember, recall, and forget operations.
- **RuleBasedReasoner:** transparent heuristic analysis. It is a baseline adapter, not a trained language model and not a substitute for semantic reasoning.
- **Tests:** standard-library unit tests for the implemented behavior.

No network service, database, cloud runtime, external model, third-party package, or automatic synchronization is required.

## Architecture

```text
Caller
  |
  v
BrainCore
  |---------------------|
  v                     v
RuleBasedReasoner    LocalMemory
  |                     |
  v                     v
AnalysisResult       Explicit state
```

The reasoning engine is replaceable behind a small interface. Future model-based reasoning, persistent storage, and an API are extension points, not features claimed by this baseline.

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies

## Run tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

## Minimal example

```python
from brain import BrainCore

brain = BrainCore()
result = brain.think("How should I organize local project files?")
print(result.intent)
print(result.keywords)

brain.remember("project", "Brain")
print(brain.recall("project"))
```

Memory is in-process and is lost when the process exits. Do not store secrets in it.

## Engineering status

| Capability | Status |
|---|---|
| Core input validation | Implemented |
| Heuristic intent analysis | Implemented |
| Keyword extraction | Implemented |
| In-process memory | Implemented |
| Unit tests | Added; execution status recorded in project history |
| Trained neural reasoning | Not implemented |
| Persistent memory | Not implemented |
| HTTP/API server | Not implemented |
| Adaptive model training | Not implemented |

## Project boundary

Brain is maintained in this repository. Keep its core independently buildable and avoid adding third-party repositories, packages, hosted services, or external synchronization without a separate explicit decision.
