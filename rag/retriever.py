"""Recuperación por similitud de vectores sobre los fragmentos de documentos.

Usa embeddings semánticos (sentence-transformers) si la librería está
instalada; de lo contrario cae automáticamente a TF-IDF (scikit-learn). En
ambos casos la búsqueda es por similitud coseno, así que la demo funciona igual
con o sin el modelo pesado.
"""

from __future__ import annotations

import numpy as np

from .ingest import Chunk


def _normalize(matrix: np.ndarray) -> np.ndarray:
    """Normaliza filas a norma 1 para que el producto punto sea coseno."""
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


class Retriever:
    """Indexa fragmentos y devuelve los más relevantes para una consulta."""

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.backend = "tfidf"
        self._model = None
        self._vectorizer = None

        texts = [c.text for c in chunks]
        self._matrix = self._build_index(texts)

    def _build_index(self, texts: list[str]) -> np.ndarray:
        # Intento 1: embeddings semánticos reales.
        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer("all-MiniLM-L6-v2")
            self.backend = "sentence-transformers (all-MiniLM-L6-v2)"
            vectors = self._model.encode(texts, convert_to_numpy=True)
            return _normalize(vectors.astype(np.float32))
        except Exception:
            # Fallback robusto: TF-IDF. Sin descargas, instalación ligera.
            from sklearn.feature_extraction.text import TfidfVectorizer

            self._vectorizer = TfidfVectorizer()
            matrix = self._vectorizer.fit_transform(texts).toarray()
            self.backend = "TF-IDF (scikit-learn)"
            return _normalize(matrix.astype(np.float32))

    def _embed_query(self, query: str) -> np.ndarray:
        if self._model is not None:
            vec = self._model.encode([query], convert_to_numpy=True)
        else:
            vec = self._vectorizer.transform([query]).toarray()
        return _normalize(vec.astype(np.float32))

    def search(self, query: str, top_k: int = 4) -> list[tuple[Chunk, float]]:
        """Devuelve los `top_k` fragmentos más similares con su puntuación."""
        if not self.chunks:
            return []
        query_vec = self._embed_query(query)
        scores = (self._matrix @ query_vec.T).ravel()
        top_idx = np.argsort(scores)[::-1][:top_k]
        return [(self.chunks[i], float(scores[i])) for i in top_idx]
