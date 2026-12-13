# Brain

Brain is an independent, local-first cognitive-processing project. Its initial implementation establishes a small, testable core for input analysis and explicit memory operations.

## Current scope

The first baseline deliberately uses only the Python standard library:

- **BrainCore:** coordinates input validation, lightweight intent classification, keyword extraction, and memory access.
- **LocalMemory:** thread-safe in-process key/value memory with explicit remember, recall, and forget operations.
- **RuleBasedReasoner:** transparent heuristic analysis. It is a baseline adapter, not a trained language model and not a substitute for semantic reasoning.
- **Tests:** standard-library unit tests for the implemented behavior.

No network service, database, cloud runtime, external model, third-party package, or automatic synchronization is required by the core.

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

## Optional predictive intelligence extension

The repository includes an opt-in R analytics extension and Python subprocess adapter under
`integrations/predictive-intelligence/`:

- **Lifespan analysis:** cohort-level Cox proportional-hazards modelling,
  survival curves, optional covariate-based curves, and diagnostics.
- **Creation forecasting:** annual invention-count forecasting with ARIMA.
- **Python bridge:** explicit JSON-over-stdin/stdout adapter with a fixed R
  entrypoint, timeout, response-size limit, and no shell execution.

The extension is not invoked automatically by `BrainCore.think()`. It does
not add third-party dependencies to the Python core, expose an HTTP service,
or persist model objects. R dependencies are opt-in. See the
[predictive intelligence guide](integrations/predictive-intelligence/README.md)
for setup, usage, data contracts, and scientific safeguards.

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies for the core
- Optional BPI bridge: R 4.1+ and the R packages documented in its guide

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
| Original core unit tests | 9 passed locally before this change |
| Optional R survival-analysis module | Added; R runtime validation pending |
| Optional R ARIMA forecasting module | Added; R runtime validation pending |
| Python-to-R bridge adapter | Added; integration validation pending |
| Bridge protocol unit tests | Added; execution pending |
| Trained neural reasoning | Not implemented |
| Persistent memory | Not implemented |
| HTTP/API server | Not implemented |
| Adaptive model training | Not implemented |

## Project boundary

Brain is maintained in this repository. Keep its core independently buildable and avoid adding third-party repositories, packages, hosted services, or external synchronization without a separate explicit decision.
