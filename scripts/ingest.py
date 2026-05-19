import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.service import RAGService


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the RAG vector index.")
    parser.add_argument("--docs", default=None, help="Document directory. Defaults to DOCS_DIR.")
    parser.add_argument("--no-rebuild", action="store_true", help="Keep current index object before building.")
    args = parser.parse_args()

    result = RAGService().ingest(docs_dir=args.docs, rebuild=not args.no_rebuild)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
