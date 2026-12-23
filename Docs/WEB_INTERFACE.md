# BrainAI web interface

Run from the repository root:

```bash
python -m brain.web --host 127.0.0.1 --port 8765
```

Then visit http://127.0.0.1:8765.

The browser UI offers:
- heuristic intent analysis via `POST /api/think`
- candidate ranking via `POST /api/rank`
- service health via `GET /api/health`

The default server uses the Python standard library. It binds to loopback and is intended for local development. It is not deployed to a public domain and does not provide authentication. Do not bind to a public interface without adding a secure deployment boundary.

The optional BERT encoder is disabled by default. Enable it explicitly with `BRAIN_ENABLE_BERT=1`; see [MODEL_INTEGRATION.md](MODEL_INTEGRATION.md).
