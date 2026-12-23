"""Prepare a BERT-Large LoRA feature-extraction adapter.

Input: JSONL rows with query, positive, and negative string fields.
This script configures training; a real run requires a curated dataset and
suitable accelerator memory. It does not claim a trained model exists.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_pairs(path: Path):
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        if not all(isinstance(item.get(key), str) and item[key].strip()
                   for key in ("query", "positive", "negative")):
            raise ValueError(f"line {line_number}: query, positive, negative must be non-empty strings")
        rows.append(item)
    if not rows:
        raise ValueError("training dataset is empty")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, type=Path, help="JSONL query/positive/negative data")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--base-model", default="bert-large-uncased")
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    args = parser.parse_args()
    if args.epochs < 1 or args.batch_size < 1 or args.learning_rate <= 0:
        parser.error("epochs, batch-size, and learning-rate must be positive")

    try:
        import torch
        from torch.utils.data import DataLoader, Dataset
        from transformers import AutoModel, AutoTokenizer
        from peft import LoraConfig, TaskType, get_peft_model
    except ImportError as exc:
        raise SystemExit("Install optional dependencies: pip install -r requirements-ml.txt") from exc

    rows = load_pairs(args.data)
    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    base = AutoModel.from_pretrained(args.base_model)
    config = LoraConfig(
        task_type=TaskType.FEATURE_EXTRACTION, r=8, lora_alpha=16,
        lora_dropout=0.1, target_modules=["query", "value"], bias="none",
    )
    model = get_peft_model(base, config)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)
    optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),
                                  lr=args.learning_rate)

    class PairDataset(Dataset):
        def __len__(self): return len(rows)
        def __getitem__(self, index): return rows[index]

    loader = DataLoader(PairDataset(), batch_size=args.batch_size, shuffle=True)
    model.train()
    for epoch in range(args.epochs):
        total = 0.0
        for batch in loader:
            losses = []
            for field in ("query", "positive", "negative"):
                tokens = tokenizer(batch[field], padding=True, truncation=True,
                                   max_length=512, return_tensors="pt").to(device)
                output = model(**tokens).last_hidden_state
                mask = tokens["attention_mask"].unsqueeze(-1).to(output.dtype)
                pooled = (output * mask).sum(1) / mask.sum(1).clamp(min=1)
                losses.append(torch.nn.functional.normalize(pooled, dim=1))
            query, positive, negative = losses
            pos = (query * positive).sum(-1)
            neg = (query * negative).sum(-1)
            loss = torch.nn.functional.softplus(neg - pos).mean()
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total += float(loss.detach())
        print(f"epoch={epoch + 1} mean_pairwise_loss={total / len(loader):.6f}")

    args.output.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(args.output)
    tokenizer.save_pretrained(args.output)
    print(f"LoRA adapter saved to {args.output}")


if __name__ == "__main__":
    main()
