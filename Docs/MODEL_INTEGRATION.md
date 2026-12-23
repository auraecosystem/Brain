# BERT-Large + LoRA model integration

## Status and scope

This repository contains an optional BERT-Large semantic encoder, optional PEFT/LoRA adapter loading, a pairwise training entrypoint, and an integration seam to the provisional LMLM Berry ranker.

This implementation is not evidence that a checkpoint has been verified, trained, or evaluated. No trained adapter is bundled. The configured base model defaults to `bert-large-uncased`; use a local verified checkpoint path for reproducibility or offline operation.

## Architecture

```text
Browser / API client
        |
        v
Brain web API (stdlib HTTP server)
        |
        v
BrainCore.rank_candidates
        |
        +---- optional BertLargeEncoder
        |          +-- AutoTokenizer / AutoModel
        |          +-- optional PEFT adapter
        |          +-- masked mean pooling
        |          +-- L2 normalization
        |
        v
LMLMBerryRanker (provisional)
```
The standard-library core remains importable without PyTorch, Transformers, or PEFT. Model dependencies load only when the optional encoder is constructed.

## Encoder contract

For token hidden states H and attention mask m, the encoder computes masked mean pooling: sum(m_i * H_i) / max(sum(m_i), 1), then L2-normalizes the pooled vector.

Query-document cosine similarity is clipped to [-1, 1] and remapped to [0, 1] using `(cosine + 1) / 2`. This is a ranking feature scale, not a probability or calibrated confidence.

BERT-Large is encoder-only; it does not generate text. Mean pooling is a baseline and should be evaluated against a contrastively fine-tuned retrieval encoder.

## LoRA configuration

The baseline configuration uses rank 8, alpha 16, dropout 0.1, target modules `query` and `value`, and feature-extraction task type.

For 24 layers and query/value projections of 1024 input/output dimensions, the nominal adapter parameter count is 786,432. Confirm actual trainable parameters from the instantiated model because module naming and targeting can differ.

## Installation and activation

```bash
python -m pip install -r requirements-ml.txt
export BRAIN_ENABLE_BERT=1
export BRAIN_BERT_MODEL=bert-large-uncased
export BRAIN_LORA_ADAPTER=/path/to/peft-adapter  # optional
python -m brain.web
```

BERT is disabled unless `BRAIN_ENABLE_BERT=1` (or true/yes), avoiding unexpected downloads. `BRAIN_BERT_MODEL` can point to a local model directory. If an adapter is configured, it is loaded on top of the base model.

## Training data and objective

The trainer expects JSONL triplets with non-empty `query`, `positive`, and `negative` strings. It uses the pairwise softplus objective:

`L = mean(softplus(sim(q, d-) - sim(q, d+)))`

This is a minimal training baseline. Production training needs held-out splits, hard-negative mining, data provenance, deduplication, leakage checks, reproducible seeds, checkpoint selection, and independent evaluation.

Run:

```bash
python training/train_lora.py --data data/pairs.jsonl --output artifacts/brain-bert-lora
```

A GPU is strongly recommended for BERT-Large. Training was not executed as part of this repository change.

## Evaluation required before production

Report at minimum Recall@K, Precision@K, MRR, nDCG@K, MAP, latency, throughput, peak memory, model load time, adapter trainable parameter count, and confidence intervals across a fixed held-out set. Compare lexical-only Berry, base BERT, BERT+LoRA, and hybrid variants. Include multilingual and out-of-domain tests if those are product requirements.

## Security and operations

The included web server binds to 127.0.0.1 by default and has no authentication. Do not expose it publicly without authentication, TLS, rate limiting, request-size enforcement at the proxy, structured logging, and a production WSGI/ASGI or reverse-proxy deployment design. The included HTTP server is a local development interface, not a production hosting stack.
Report Recall@K, Precision@K, MRR, nDCG@K, MAP, latency, throughput, peak memory, model load time, adapter trainable parameter count, and confidence intervals across a fixed held-out set. Compare lexical-only Berry, base BERT, BERT+LoRA, and hybrid variants. Include multilingual and out-of-domain tests if required.

## Security and operations

The included web server binds to 127.0.0.1 by default and has no authentication. Do not expose it publicly without authentication, TLS, rate limiting, structured logging, and a production deployment boundary. The included HTTP server is a local development interface, not a production hosting stack.
