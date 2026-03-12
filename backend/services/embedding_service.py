import hashlib
import pickle
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
BASE_DIR = Path(__file__).resolve().parents[2]
CACHE_PATH = BASE_DIR / "models" / "embedding_cache.pkl"


class EmbeddingService:
    def __init__(self) -> None:
        self.model = SentenceTransformer(MODEL_NAME)
        self.questions: list[str] = []
        self.answers: list[str] = []
        self.embeddings: np.ndarray | None = None

    def _compute_hash(self, questions: list[str]) -> str:
        joined = "||".join(questions)
        return hashlib.sha256(joined.encode("utf-8")).hexdigest()

    def load(self, kb_entries: list[dict]) -> None:
        self.questions = [entry["question"] for entry in kb_entries]
        self.answers = [entry["answer"] for entry in kb_entries]

        if not self.questions:
            self.embeddings = np.empty((0, 384), dtype=np.float32)
            return

        cache_key = self._compute_hash(self.questions)
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)

        if CACHE_PATH.exists():
            with CACHE_PATH.open("rb") as f:
                cached = pickle.load(f)
            if cached.get("key") == cache_key:
                self.embeddings = cached["embeddings"]
                return

        self.embeddings = self.model.encode(
            self.questions,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        with CACHE_PATH.open("wb") as f:
            pickle.dump({"key": cache_key, "embeddings": self.embeddings}, f)

    def search(self, query: str) -> tuple[str, str, float]:
        if self.embeddings is None or not len(self.questions):
            return "", "I currently have no knowledge base entries.", 0.0

        query_embedding = self.model.encode(query, convert_to_numpy=True, normalize_embeddings=True)
        scores = np.dot(self.embeddings, query_embedding)
        best_index = int(np.argmax(scores))
        return self.questions[best_index], self.answers[best_index], float(scores[best_index])