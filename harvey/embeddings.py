"""Local Semantic Embeddings and Matching Engine for Harvey AI Sales Agent.

Computes semantic similarity locally between prospect context and product ICPs
using local vector space modeling (TF-IDF + Cosine Similarity) or local SentenceTransformers.
Zero external API calls. 100% offline capable.
"""

from __future__ import annotations

import logging
from typing import Any

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    TfidfVectorizer = None  # type: ignore[assignment,misc]
    cosine_similarity = None  # type: ignore[assignment]

logger = logging.getLogger("harvey.embeddings")


class LocalEmbeddingEngine:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._st_model = None
        self._tried_loading_st = False

    def _get_sentence_transformer(self):
        if not self._tried_loading_st:
            self._tried_loading_st = True
            try:
                from sentence_transformers import SentenceTransformer
                self._st_model = SentenceTransformer(self.model_name)
                logger.info(f"Loaded local SentenceTransformer model: {self.model_name}")
            except Exception as e:
                logger.debug(f"SentenceTransformer not loaded ({e}); using local TF-IDF vectorizer fallback.")
        return self._st_model

    def compute_similarity(self, text_a: str, text_b: str) -> float:
        """Compute cosine similarity between two texts (0.0 to 1.0)."""
        if not text_a.strip() or not text_b.strip():
            return 0.0

        st = self._get_sentence_transformer()
        if st is not None:
            try:
                embeddings = st.encode([text_a, text_b])
                score = float(cosine_similarity([embeddings[0]], [embeddings[1]])[0][0])
                return max(0.0, min(1.0, round(score, 3)))
            except Exception:
                pass

        # Robust, high-speed, 100% offline local vectorizer fallback
        try:
            vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
            matrix = vec.fit_transform([text_a, text_b])
            score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
            return max(0.0, min(1.0, round(score, 3)))
        except Exception:
            # Token overlap fallback
            tokens_a = set(text_a.lower().split())
            tokens_b = set(text_b.lower().split())
            if not tokens_a or not tokens_b:
                return 0.0
            jaccard = len(tokens_a & tokens_b) / len(tokens_a | tokens_b)
            return round(jaccard, 3)

    def match_best_product(self, prospect_summary: str, products: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, float]:
        """Rank products by semantic fit against a prospect's profile."""
        if not products:
            return None, 0.0

        scored = []
        for prod in products:
            prod_text = f"{prod.get('name', '')} {prod.get('category', '')} {prod.get('description', '')} {' '.join(prod.get('value_props', []))}"
            sim = self.compute_similarity(prospect_summary, prod_text)
            scored.append((prod, sim))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[0]


embedding_engine = LocalEmbeddingEngine()
