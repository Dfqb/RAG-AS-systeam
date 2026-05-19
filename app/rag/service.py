import time
from pathlib import Path

from app.core.config import settings
from app.models.schemas import IngestResponse, QAResponse, Source
from app.rag.document_loader import DocumentLoader
from app.rag.embeddings import create_embedding_model
from app.rag.generator import AnswerGenerator
from app.rag.splitter import TextSplitter
from app.rag.vector_store import VectorStore


class RAGService:
    def __init__(self) -> None:
        self.embedding_model = create_embedding_model()
        self.vector_store = VectorStore(settings.index_dir, self.embedding_model.dimension, settings.vector_backend)
        self.generator = AnswerGenerator()

    def ingest(self, docs_dir: str | None = None, rebuild: bool = True) -> IngestResponse:
        target_dir = Path(docs_dir) if docs_dir else settings.docs_dir
        loader = DocumentLoader()
        splitter = TextSplitter(settings.chunk_size, settings.chunk_overlap)

        documents = loader.load_dir(target_dir)
        chunks = splitter.split_documents(documents)
        if not chunks:
            raise ValueError("No text chunks generated from documents.")

        vectors = self.embedding_model.embed([chunk.text for chunk in chunks])
        if rebuild:
            self.vector_store = VectorStore(settings.index_dir, self.embedding_model.dimension, settings.vector_backend)
        self.vector_store.build(chunks, vectors)
        return IngestResponse(documents=len(documents), chunks=len(chunks), index_dir=str(settings.index_dir))

    def search(self, query: str, top_k: int | None = None, score_threshold: float | None = None) -> list[dict[str, object]]:
        top_k = top_k or settings.default_top_k
        threshold = settings.default_score_threshold if score_threshold is None else score_threshold
        query_vector = self.embedding_model.embed([query])[0]
        return self.vector_store.search(query_vector, top_k=top_k, score_threshold=threshold)

    def answer(self, question: str, top_k: int | None = None, score_threshold: float | None = None) -> QAResponse:
        started = time.perf_counter()
        contexts = self.search(question, top_k=top_k, score_threshold=score_threshold)
        answer = self.generator.generate(question, contexts)
        latency_ms = int((time.perf_counter() - started) * 1000)
        sources = [Source(**item) for item in contexts]
        return QAResponse(answer=answer, sources=sources, latency_ms=latency_ms)
