import json
from pathlib import Path

import numpy as np

from app.rag.splitter import Chunk


class VectorStore:
    def __init__(self, index_dir: str | Path, dimension: int, backend: str = "faiss") -> None:
        self.index_dir = Path(index_dir)
        self.dimension = dimension
        self.backend = backend.lower()
        self.records: list[dict[str, object]] = []
        self.vectors: np.ndarray | None = None
        self._faiss_index = None

    def build(self, chunks: list[Chunk], vectors: np.ndarray) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.records = [{"text": chunk.text, "metadata": chunk.metadata} for chunk in chunks]
        self.vectors = vectors.astype(np.float32)
        self._build_faiss_if_available()
        self.save()

    def load(self) -> None:
        records_path = self.index_dir / "records.json"
        vectors_path = self.index_dir / "vectors.npy"
        if not records_path.exists() or not vectors_path.exists():
            raise RuntimeError("Vector index not found. Run ingest first.")
        self.records = json.loads(records_path.read_text(encoding="utf-8"))
        self.vectors = np.load(vectors_path).astype(np.float32)
        self._build_faiss_if_available()

    def save(self) -> None:
        (self.index_dir / "records.json").write_text(json.dumps(self.records, ensure_ascii=False, indent=2), encoding="utf-8")
        if self.vectors is not None:
            np.save(self.index_dir / "vectors.npy", self.vectors)

    def search(self, query_vector: np.ndarray, top_k: int, score_threshold: float) -> list[dict[str, object]]:
        if not self.records or self.vectors is None:
            self.load()

        query = query_vector.reshape(1, -1).astype(np.float32)
        if self._faiss_index is not None:
            scores, indices = self._faiss_index.search(query, min(top_k, len(self.records)))
            pairs = zip(indices[0].tolist(), scores[0].tolist(), strict=False)
        else:
            sims = np.dot(self.vectors, query[0])
            best = np.argsort(-sims)[:top_k]
            pairs = ((int(index), float(sims[index])) for index in best)

        results: list[dict[str, object]] = []
        for index, score in pairs:
            if index < 0 or score < score_threshold:
                continue
            record = self.records[index]
            metadata = record["metadata"]
            results.append(
                {
                    "source": str(metadata.get("source", "")),
                    "page": metadata.get("page"),
                    "chunk_id": str(metadata.get("chunk_id", "")),
                    "score": round(float(score), 4),
                    "content": str(record["text"]),
                }
            )
        return results

    def _build_faiss_if_available(self) -> None:
        if self.backend != "faiss" or self.vectors is None:
            self._faiss_index = None
            return
        try:
            import faiss
        except ImportError:
            self._faiss_index = None
            return
        index = faiss.IndexFlatIP(self.dimension)
        index.add(self.vectors)
        self._faiss_index = index
