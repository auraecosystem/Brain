"""Local web interface and JSON API for Brain; standard-library only."""

from __future__ import annotations

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from . import BrainCore, RankingCandidate

WEB_ROOT = Path(__file__).resolve().parent.parent / "web"


class BrainRequestHandler(BaseHTTPRequestHandler):
    brain = BrainCore()
    encoder = None
    encoder_attempted = False
    encoder_error = None

    @classmethod
    def semantic_encoder(cls):
        import os
        if cls.encoder_attempted:
            return cls.encoder
        cls.encoder_attempted = True
        if os.environ.get("BRAIN_ENABLE_BERT", "").lower() not in ("1", "true", "yes"):
            return None
        model_path = os.environ.get("BRAIN_BERT_MODEL", "bert-large-uncased")
        adapter_path = os.environ.get("BRAIN_LORA_ADAPTER")
        try:
            from .models.bert_encoder import BertLargeEncoder
            cls.encoder = BertLargeEncoder(model_path, adapter_path)
        except Exception as exc:
            cls.encoder_error = str(exc)
            cls.encoder = None
        return cls.encoder

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            return self._json(200, {
                "status": "ok", "service": "Brain",
                "model": "BERT-Large + LoRA" if self.encoder is not None else "rule-based baseline",
                "semantic_encoder_loaded": self.encoder is not None,
            })
        relative = "index.html" if parsed.path in ("/", "") else unquote(parsed.path.lstrip("/"))
        target = (WEB_ROOT / relative).resolve()
        if WEB_ROOT.resolve() not in target.parents and target != WEB_ROOT.resolve():
            return self._json(403, {"error": "forbidden"})
        if not target.is_file():
            return self._json(404, {"error": "not found"})
        content = target.read_bytes()
        content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        if urlparse(self.path).path not in ("/api/think", "/api/rank"):
            return self._json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 1_000_000:
                return self._json(413, {"error": "request body must be between 1 byte and 1 MB"})
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("JSON body must be an object")
            if self.path == "/api/think":
                result = self.brain.think(payload.get("text", ""))
                return self._json(200, {
                    "intent": result.intent,
                    "keywords": list(result.keywords),
                    "rules_fired": list(result.rules_fired),
                    "note": "Heuristic analysis; not a trained language model.",
                })
            query = payload.get("query", "")
            candidates = payload.get("candidates", [])
            if not isinstance(candidates, list):
                raise ValueError("candidates must be an array")
            encoder = self.semantic_encoder()
            semantic_scores = {}
            if encoder is not None and any(item.get("semantic_score") is None for item in candidates):
                missing = [item for item in candidates if item.get("semantic_score") is None]
                values = encoder.similarity(query, [item["text"] for item in missing])
                semantic_scores = {item["id"]: value for item, value in zip(missing, values)}
            ranked = self.brain.rank_candidates(query, [
                RankingCandidate(
                    candidate_id=item["id"], text=item["text"],
                    semantic_score=(item.get("semantic_score") if item.get("semantic_score") is not None else semantic_scores.get(item["id"])),
                    recency_score=item.get("recency_score"),
                    memory_score=item.get("memory_score"),
                    quality_score=item.get("quality_score"),
                ) for item in candidates
            ])
            return self._json(200, {"results": [{
                "id": item.candidate.candidate_id,
                "text": item.candidate.text,
                "score": item.score,
                "features": dict(item.feature_scores),
                "weights": dict(item.effective_weights),
            } for item in ranked], "ranker": "provisional LMLM Berry",
                "semantic_encoder": "enabled" if encoder is not None else "disabled",
                "semantic_encoder_error": self.encoder_error if encoder is None else None})
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            return self._json(400, {"error": str(exc)})

    def log_message(self, format: str, *args) -> None:
        # Keep request logs concise; deployments should configure structured logs.
        super().log_message(format, *args)


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Run the local Brain web interface")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), BrainRequestHandler)
    print(f"Brain web interface: http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
