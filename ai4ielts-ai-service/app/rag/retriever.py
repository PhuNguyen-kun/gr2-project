from __future__ import annotations

import glob
import os
from dataclasses import dataclass
from typing import List, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class RetrievedChunk:
    doc_id: str
    text: str
    score: float


class TfidfRetriever:
    """
    Lightweight retrieval using TF-IDF over local guideline documents.

    This avoids external vector DB dependencies while still providing a real
    retrieval step for RAG.
    """

    def __init__(self, docs_glob: str, chunk_size: int = 800, chunk_overlap: int = 120):
        self.docs_glob = docs_glob
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self._vectorizer: TfidfVectorizer | None = None
        self._chunks: List[Tuple[str, str]] = []
        self._matrix = None

        self._build()

    def _build(self) -> None:
        paths = sorted(glob.glob(self.docs_glob))
        if not paths:
            self._vectorizer = TfidfVectorizer(stop_words="english")
            self._chunks = []
            self._matrix = None
            return

        chunks: List[Tuple[str, str]] = []
        for path in paths:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read().strip()
            if not text:
                continue
            for c in self._chunk_text(text):
                chunks.append((os.path.basename(path), c))

        self._chunks = chunks
        self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1)
        self._matrix = self._vectorizer.fit_transform([c for (_, c) in chunks])

    def _chunk_text(self, text: str) -> List[str]:
        if len(text) <= self.chunk_size:
            return [text]

        out: List[str] = []
        start = 0
        while start < len(text):
            end = min(len(text), start + self.chunk_size)
            out.append(text[start:end].strip())
            if end == len(text):
                break
            start = max(0, end - self.chunk_overlap)
        return [c for c in out if c]

    def retrieve(self, query: str, k: int = 4) -> List[RetrievedChunk]:
        if not self._chunks or self._vectorizer is None or self._matrix is None:
            return []

        qv = self._vectorizer.transform([query])
        sims = cosine_similarity(qv, self._matrix)[0]
        top_idx = sims.argsort()[::-1][:k]

        results: List[RetrievedChunk] = []
        for idx in top_idx:
            doc_id, text = self._chunks[idx]
            score = float(sims[idx])
            if score <= 0:
                continue
            results.append(RetrievedChunk(doc_id=doc_id, text=text, score=score))
        return results

