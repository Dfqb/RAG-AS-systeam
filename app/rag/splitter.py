from dataclasses import dataclass

from app.rag.document_loader import Document


@dataclass
class Chunk:
    text: str
    metadata: dict[str, object]


class TextSplitter:
    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_documents(self, documents: list[Document]) -> list[Chunk]:
        chunks: list[Chunk] = []
        for document in documents:
            for index, text in enumerate(self._split_text(document.text)):
                metadata = dict(document.metadata)
                metadata["chunk_index"] = index
                metadata["chunk_id"] = f"{metadata.get('file_name', 'doc')}:{metadata.get('page') or 0}:{index}"
                chunks.append(Chunk(text=text, metadata=metadata))
        return chunks

    def _split_text(self, text: str) -> list[str]:
        normalized = "\n".join(line.strip() for line in text.splitlines() if line.strip())
        if not normalized:
            return []

        parts: list[str] = []
        start = 0
        while start < len(normalized):
            end = min(start + self.chunk_size, len(normalized))
            if end < len(normalized):
                boundary = max(normalized.rfind("\n", start, end), normalized.rfind("。", start, end), normalized.rfind(".", start, end))
                if boundary > start + self.chunk_size // 2:
                    end = boundary + 1
            chunk = normalized[start:end].strip()
            if chunk:
                parts.append(chunk)
            if end >= len(normalized):
                break
            start = max(0, end - self.chunk_overlap)
        return parts
