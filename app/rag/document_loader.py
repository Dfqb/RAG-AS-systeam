from dataclasses import dataclass
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None


SUPPORTED_SUFFIXES = {".pdf", ".md", ".markdown", ".txt"}


@dataclass
class Document:
    text: str
    metadata: dict[str, object]


class DocumentLoader:
    def load_dir(self, docs_dir: str | Path) -> list[Document]:
        root = Path(docs_dir)
        if not root.exists():
            raise FileNotFoundError(f"Document directory does not exist: {root}")
        files = sorted(path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES)
        if not files:
            raise ValueError(f"No supported documents found in: {root}")

        documents: list[Document] = []
        for path in files:
            documents.extend(self.load_file(path))
        return documents

    def load_file(self, path: Path) -> list[Document]:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            return self._load_pdf(path)
        if suffix in {".md", ".markdown", ".txt"}:
            return [self._load_text(path)]
        return []

    def _load_text(self, path: Path) -> Document:
        text = path.read_text(encoding="utf-8", errors="ignore")
        return Document(
            text=text,
            metadata={
                "source": str(path),
                "page": None,
                "file_name": path.name,
                "file_type": path.suffix.lower().lstrip("."),
            },
        )

    def _load_pdf(self, path: Path) -> list[Document]:
        if PdfReader is None:
            raise RuntimeError("pypdf is required to parse PDF files. Run: pip install -r requirements.txt")
        reader = PdfReader(str(path))
        docs: list[Document] = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if not text.strip():
                continue
            docs.append(
                Document(
                    text=text,
                    metadata={
                        "source": str(path),
                        "page": index,
                        "file_name": path.name,
                        "file_type": "pdf",
                    },
                )
            )
        return docs
