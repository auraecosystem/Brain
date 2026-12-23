"""Optional BERT-Large semantic encoder with optional PEFT adapter loading.

Dependencies are imported only when an encoder is instantiated. The default
model identifier is bert-large-uncased. This encoder is not a generative model.
"""

from __future__ import annotations

import math
from typing import Sequence


class ModelDependencyError(RuntimeError):
    """Raised when optional neural-model dependencies are unavailable."""


class BertLargeEncoder:
    """Encode text with BERT-Large and return cosine similarities in [0, 1].

    LoRA adapters are loaded when adapter_path is supplied. A directory
    containing a merged model can instead be passed as model_name_or_path.
    """

    def __init__(
        self,
        model_name_or_path: str = "bert-large-uncased",
        adapter_path: str | None = None,
        device: str | None = None,
        max_length: int = 512,
    ) -> None:
        try:
            import torch
            from transformers import AutoModel, AutoTokenizer
        except ImportError as exc:
            raise ModelDependencyError(
                "Install optional dependencies with: pip install -r requirements-ml.txt"
            ) from exc

        if not isinstance(max_length, int) or isinstance(max_length, bool) or not 1 <= max_length <= 512:
            raise ValueError("max_length must be an integer from 1 to 512")

        self._torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.max_length = max_length
        self.tokenizer = AutoTokenizer.from_pretrained(model_name_or_path)
        self.model = AutoModel.from_pretrained(model_name_or_path)

        if adapter_path:
            try:
                from peft import PeftModel
            except ImportError as exc:
                raise ModelDependencyError(
                    "PEFT is required to load a LoRA adapter; install requirements-ml.txt"
                ) from exc
            self.model = PeftModel.from_pretrained(self.model, adapter_path)

        self.model.to(self.device)
        self.model.eval()

    def encode(self, texts: Sequence[str]):
        """Return L2-normalized masked-mean embeddings (N, hidden_size)."""
        if isinstance(texts, (str, bytes)):
            raise TypeError("texts must be a sequence of strings, not one string")
        if any(not isinstance(text, str) or not text.strip() for text in texts):
            raise ValueError("every text must be a non-empty string")
        if not texts:
            return self._torch.empty((0, self.model.config.hidden_size), device=self.device)

        torch = self._torch
        batch = self.tokenizer(
            list(texts), padding=True, truncation=True,
            max_length=self.max_length, return_tensors="pt",
        )
        batch = {key: value.to(self.device) for key, value in batch.items()}
        with torch.inference_mode():
            output = self.model(**batch)
            hidden = output.last_hidden_state
            mask = batch["attention_mask"].unsqueeze(-1).to(hidden.dtype)
            pooled = (hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1.0)
            return torch.nn.functional.normalize(pooled, p=2, dim=1)

    def similarity(self, query: str, documents: Sequence[str]) -> list[float]:
        """Return cosine similarities remapped from [-1,1] to [0,1].

        The remapping is a ranking feature scale, not a calibrated probability.
        """
        if not documents:
            return []
        vectors = self.encode([query, *documents])
        cosine = vectors[1:] @ vectors[0]
        return [float(value) for value in ((cosine.clamp(-1, 1) + 1) / 2).cpu().tolist()]
