import hashlib
import math
import os
import re
from typing import List

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.embeddings import Embeddings


class LocalHashEmbeddings(Embeddings):
    """Deterministic offline embeddings fallback when model download is unavailable."""

    def __init__(self, dimension: int = 384):
        self.dimension = dimension

    def __call__(self, text: str) -> List[float]:
        return self.embed_query(text)

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r"[A-Za-z0-9_\-]+", (text or "").lower())

    def _embed(self, text: str) -> List[float]:
        vector = [0.0] * self.dimension
        tokens = self._tokenize(text)

        if not tokens:
            return vector

        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            for offset in range(0, len(digest), 4):
                chunk = digest[offset: offset + 4]
                bucket = int.from_bytes(chunk, "big") % self.dimension
                sign = 1.0 if chunk[0] % 2 == 0 else -1.0
                vector[bucket] += sign

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector

        return [value / norm for value in vector]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed(text)


def get_embeddings():
    cache_dir = os.path.join(os.getcwd(), ".cache", "huggingface")
    os.makedirs(cache_dir, exist_ok=True)

    os.environ.setdefault("HF_HOME", cache_dir)
    os.environ.setdefault("TRANSFORMERS_CACHE", cache_dir)

    use_hf = os.getenv("VECTORVAULT_USE_HF_EMBEDDINGS", "0") == "1"
    if not use_hf:
        print("Using local hash embeddings.")
        return LocalHashEmbeddings()

    try:
        return HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            cache_folder=cache_dir,
        )
    except Exception as exc:
        print(f"Falling back to local hash embeddings: {exc}")
        return LocalHashEmbeddings()
