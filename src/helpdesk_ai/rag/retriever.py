"""Local TF-IDF retrieval over Markdown knowledge-base documents."""

from __future__ import annotations

import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from helpdesk_ai.config import settings
from helpdesk_ai.domain import RetrievedDocument


class KnowledgeRetriever:
    """A small, dependency-light retrieval system used before a vector database."""

    def __init__(self, docs_dir: Path | None = None) -> None:
        self.docs_dir = docs_dir or settings.docs_dir
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.documents: list[dict[str, str]] = []
        self.document_matrix = None

    @property
    def is_ready(self) -> bool:
        """Report whether documents have been loaded and vectorized."""
        return bool(self.documents) and self.document_matrix is not None

    def load(self) -> None:
        """Read Markdown files and build the searchable document matrix."""
        paths = sorted(self.docs_dir.glob("*.md"))
        if not paths:
            raise FileNotFoundError(f"No Markdown documents found in {self.docs_dir}")

        self.documents = []
        for path in paths:
            content = path.read_text(encoding="utf-8").strip()
            title_match = re.search(r"^#\s+(.+)$", content, flags=re.MULTILINE)
            title = (
                title_match.group(1).strip() if title_match else path.stem.replace("-", " ").title()
            )
            self.documents.append({"title": title, "source": path.name, "content": content})

        self.document_matrix = self.vectorizer.fit_transform(
            document["content"] for document in self.documents
        )

    def search(self, query: str, limit: int = 3) -> list[RetrievedDocument]:
        """Return the most similar knowledge-base documents for a query."""
        if not query.strip():
            raise ValueError("Search query must not be empty.")
        if not self.is_ready:
            self.load()

        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.document_matrix).flatten()
        ranked_indexes = scores.argsort()[::-1][:limit]
        return [
            RetrievedDocument(
                title=self.documents[index]["title"],
                source=self.documents[index]["source"],
                content=self.documents[index]["content"],
                score=round(float(scores[index]), 4),
            )
            for index in ranked_indexes
            if scores[index] > 0
        ]
