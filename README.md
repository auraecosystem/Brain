<img width="1125" height="766" alt="IMG_0342" src="https://github.com/user-attachments/assets/0df33964-3ed1-4cc1-b677-180dd46c8aef" />


# Brain

Brain is an independent, local-first cognitive-processing project. Its implementation establishes a small, testable core for input analysis, hybrid candidate ranking, and explicit memory operations.

## Current scope

The baseline deliberately keeps its core on the Python standard library:

- **BrainCore:** coordinates lightweight intent analysis, candidate ranking, and memory access.
- **LocalMemory:** thread-safe in-process key/value memory with explicit remember, recall, and forget operations.
- **RuleBasedReasoner:** transparent heuristic analysis. It is a baseline adapter, not a trained language model and not a substitute for semantic reasoning.
- **LMLMBerryRanker:** provisional, configurable hybrid ranker with lexical relevance and optional semantic, recency, memory, and quality signals. Its formula is an explicit engineering baseline, not a recovered canonical LMLM Berry specification.
- **Tests:** standard-library unit tests for implemented behavior.

No network service, database, cloud runtime, external model, third-party package, or automatic synchronization is required by the core.

## Architecture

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

The reasoner and ranker are replaceable components. The ranker accepts model-produced semantic scores, but does not load BERT or LoRA itself. This keeps model inference optional and prevents the standard-library core from acquiring heavyweight ML dependencies.

## Provisional LMLM Berry ranking

The current baseline combines up to five normalized signals:

| Signal | Default weight | Meaning |
|---|---:|---|
| Semantic | 0.35 | Optional semantic similarity score supplied by an encoder/adapter |
| Lexical | 0.25 | Fraction of unique query tokens found in candidate text |
| Recency | 0.15 | Optional caller-supplied recency score |
| Memory | 0.15 | Optional caller-supplied memory relevance score |
| Quality | 0.10 | Optional caller-supplied quality score |

Each supplied score must be in [0, 1]. The ranker identifies which optional signals are present anywhere in the candidate batch, then renormalizes the configured weights once for the entire batch. A missing candidate-level signal contributes zero. This keeps score scales comparable across candidates. Results include observed feature scores and the shared effective weights. Ties preserve input order.

This is a provisional design. It must not be described as the original or definitive LMLM Berry algorithm until its source specification is recovered and validated.

### Usage

~~~python
from brain import BrainCore, RankingCandidate

brain = BrainCore()
ranked = brain.rank_candidates(
    "BERT semantic retrieval",
    [
        RankingCandidate(
            "doc-a",
            "BERT encoder and semantic retrieval",
            semantic_score=0.92,
            recency_score=0.8,
            memory_score=0.7,
            quality_score=0.9,
        ),
        RankingCandidate("doc-b", "Unrelated notes"),
    ],
)

for item in ranked:
    print(item.candidate.candidate_id, item.score, item.feature_scores)
~~~

The semantic_score field is an integration seam for a BERT/LoRA encoder or another semantic model. The ranker does not claim that such a model is bundled or trained in this repository.

## Optional predictive intelligence extension

The repository includes an opt-in R analytics extension and Python subprocess adapter under
[integrations/predictive-intelligence/](integrations/predictive-intelligence/):

- **Lifespan analysis:** cohort-level Cox proportional-hazards modelling,
  survival curves, optional covariate-based curves, and diagnostics.
- **Creation forecasting:** annual invention-count forecasting with ARIMA.
- **Python bridge:** explicit JSON-over-stdin/stdout adapter with a fixed R
  entrypoint, timeout, response-size limit, and no shell execution.

The extension is not invoked automatically by BrainCore.think(). It
does not add third-party dependencies to the Python core, expose an HTTP service,
or persist model objects. R dependencies are opt-in. See the
[predictive intelligence guide](integrations/predictive-intelligence/README.md)
for setup, usage, data contracts, and scientific safeguards.

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies for the core
- Optional BPI bridge: R 4.1+ and the R packages documented in its guide

## Run tests

From the repository root:

~~~bash
python -m unittest discover -s tests -v
~~~

## Minimal example

~~~python
from brain import BrainCore

brain = BrainCore()
result = brain.think("How should I organize local project files?")
print(result.intent)
print(result.keywords)

brain.remember("project", "Brain")
print(brain.recall("project"))
~~~

Memory is in-process and is lost when the process exits. Do not store secrets in it.

## Engineering status

| Capability | Status |
|---|---|
| Core input validation | Implemented |
| Heuristic intent analysis | Implemented |
| Keyword extraction | Implemented |
| In-process memory | Implemented |
| Provisional configurable hybrid ranking | Implemented |
| BERT-Large inference integration | Not implemented |
| LoRA training or adapter loading | Not implemented |
| Canonical LMLM Berry formula | Not verified |
| Optional R survival-analysis module | Added; R runtime validation pending |
| Optional R ARIMA forecasting module | Added; R runtime validation pending |
| Python-to-R bridge adapter | Added; integration validation pending |
| Trained neural reasoning | Not implemented |
| Persistent memory | Not implemented |
| HTTP/API server | Not implemented |
| Adaptive model training | Not implemented |

## Project boundary

Brain is maintained in this repository. Keep its core independently buildable and avoid adding third-party repositories, packages, hosted services, or external synchronization without a separate explicit decision.


## BrainAI web interface

A browser interface and local JSON API are included. The server uses only the Python standard library unless the optional neural encoder is explicitly enabled.

Start it from the repository root:

```bash
python -m brain.web --host 127.0.0.1 --port 8765
```

Open **http://127.0.0.1:8765**. The interface exposes heuristic intent analysis and provisional LMLM Berry candidate ranking. API endpoints:

- `GET /api/health`
- `POST /api/think` with `{"text":"your input"}`
- `POST /api/rank` with `{"query":"...","candidates":[{"id":"a","text":"..."}]}`

The service binds to loopback by default. Do not expose it to a network or the public internet without adding authentication, TLS, request limits, and an appropriate deployment boundary. The local interface is not a hosted public website.

### Enable optional BERT-Large + LoRA inference

Install the optional stack and provide a compatible model/adaptor:

```bash
python -m pip install -r requirements-ml.txt
export BRAIN_ENABLE_BERT=1
export BRAIN_BERT_MODEL=bert-large-uncased
# Optional PEFT adapter directory:
export BRAIN_LORA_ADAPTER=/absolute/path/to/adapter
python -m brain.web
```

BERT loading is opt-in to avoid unexpected model downloads. If no adapter is supplied, the base BERT encoder can still provide semantic features; this does not mean it is LoRA-fine-tuned. The current encoder uses masked mean pooling and maps cosine similarity from [-1, 1] to [0, 1] for the ranker's feature scale. These values are not calibrated probabilities.

### Train a LoRA adapter

Prepare UTF-8 JSONL with one object per line:

```json
{"query":"BERT semantic retrieval","positive":"A semantic encoder ranks relevant passages","negative":"A recipe for tomato soup"}
```

Then run:

```bash
python training/train_lora.py --data data/pairs.jsonl --output artifacts/brain-bert-lora
```

Training has not been run and no trained adapter is bundled. BERT-Large fine-tuning is resource-intensive; validate dataset quality, accelerator memory, retrieval metrics, and adapter compatibility before production use. See [the model integration guide](Docs/MODEL_INTEGRATION.md).
