from __future__ import annotations

from collections import Counter

import numpy as np

from .documents import tokenize
from .schema import Document, RetrievedDocument


class TfidfVectorStore:
    def __init__(self, documents: list[Document]):
        self.documents = documents
        self.vocabulary: dict[str, int] = {}
        self.idf = np.array([])
        self.matrix = np.zeros((0, 0))
        self._fit()

    def _fit(self) -> None:
        tokenized = [tokenize(document.text) for document in self.documents]
        terms = sorted({term for tokens in tokenized for term in tokens})
        self.vocabulary = {term: index for index, term in enumerate(terms)}
        if not terms:
            return

        df = np.zeros(len(terms), dtype=float)
        for tokens in tokenized:
            for term in set(tokens):
                df[self.vocabulary[term]] += 1

        n_docs = max(1, len(tokenized))
        self.idf = np.log((1 + n_docs) / (1 + df)) + 1
        self.matrix = np.vstack([self._vectorize_tokens(tokens) for tokens in tokenized])

    def _vectorize_tokens(self, tokens: list[str]) -> np.ndarray:
        vector = np.zeros(len(self.vocabulary), dtype=float)
        counts = Counter(tokens)
        for term, count in counts.items():
            index = self.vocabulary.get(term)
            if index is not None:
                vector[index] = count
        if vector.sum():
            vector = vector / vector.sum()
        vector = vector * self.idf
        norm = np.linalg.norm(vector)
        return vector / norm if norm else vector

    def search(self, query: str, k: int = 5) -> list[RetrievedDocument]:
        query_vector = self._vectorize_tokens(tokenize(query))
        if self.matrix.size == 0 or np.linalg.norm(query_vector) == 0:
            return []
        scores = self.matrix @ query_vector
        ranked = np.argsort(scores)[::-1][:k]
        return [
            RetrievedDocument(doc=self.documents[index], score=float(scores[index]))
            for index in ranked
            if scores[index] > 0
        ]

