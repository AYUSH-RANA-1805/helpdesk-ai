"""Train a small neural ticket-category classifier with PyTorch.

Install the optional dependencies first:
    python -m pip install -e ".[deep-learning]"
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split


def tokenize(text: str) -> list[str]:
    """Apply the intentionally simple tokenizer used by this learning experiment."""
    return text.lower().replace("?", "").replace(".", "").split()


def run_experiment(data_path: Path, output_path: Path, epochs: int) -> float:
    """Train an embedding-average network and return held-out accuracy."""
    try:
        import torch
        from torch import nn
        from torch.utils.data import DataLoader, TensorDataset
    except ImportError as error:
        raise RuntimeError(
            'Install optional dependencies with: pip install -e ".[deep-learning]"'
        ) from error

    frame = pd.read_csv(data_path)
    train_frame, test_frame = train_test_split(
        frame,
        test_size=0.25,
        random_state=42,
        stratify=frame["category"],
    )
    counts = Counter(token for text in train_frame["text"] for token in tokenize(text))
    vocabulary = {"<pad>": 0, "<unk>": 1}
    vocabulary.update({word: index for index, word in enumerate(sorted(counts), start=2)})
    labels = {label: index for index, label in enumerate(sorted(frame["category"].unique()))}
    max_length = 32

    def encode_texts(texts: pd.Series) -> torch.Tensor:
        rows = []
        for text in texts:
            tokens = [vocabulary.get(token, 1) for token in tokenize(text)][:max_length]
            rows.append(tokens + [0] * (max_length - len(tokens)))
        return torch.tensor(rows, dtype=torch.long)

    def encode_labels(values: pd.Series) -> torch.Tensor:
        return torch.tensor([labels[value] for value in values], dtype=torch.long)

    class TicketNetwork(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.embedding = nn.Embedding(len(vocabulary), 32, padding_idx=0)
            self.output = nn.Linear(32, len(labels))

        def forward(self, token_ids: torch.Tensor) -> torch.Tensor:
            mask = (token_ids != 0).unsqueeze(-1)
            embeddings = self.embedding(token_ids) * mask
            pooled = embeddings.sum(dim=1) / mask.sum(dim=1).clamp(min=1)
            return self.output(pooled)

    torch.manual_seed(42)
    model = TicketNetwork()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss_function = nn.CrossEntropyLoss()
    training_data = TensorDataset(
        encode_texts(train_frame["text"]),
        encode_labels(train_frame["category"]),
    )

    model.train()
    for _ in range(epochs):
        for token_ids, targets in DataLoader(training_data, batch_size=8, shuffle=True):
            optimizer.zero_grad()
            loss = loss_function(model(token_ids), targets)
            loss.backward()
            optimizer.step()

    model.eval()
    with torch.no_grad():
        predictions = model(encode_texts(test_frame["text"])).argmax(dim=1)
        expected = encode_labels(test_frame["category"])
        accuracy = float((predictions == expected).float().mean())

    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), output_path)
    output_path.with_suffix(".json").write_text(
        json.dumps({"accuracy": accuracy, "vocabulary": vocabulary, "labels": labels}, indent=2),
        encoding="utf-8",
    )
    return accuracy


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/tickets.csv"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/pytorch/category.pt"))
    parser.add_argument("--epochs", type=int, default=30)
    args = parser.parse_args()
    print(f"Held-out accuracy: {run_experiment(args.data, args.output, args.epochs):.4f}")


if __name__ == "__main__":
    main()
