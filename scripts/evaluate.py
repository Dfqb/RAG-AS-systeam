import argparse
import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.service import RAGService


def load_jsonl(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the RAG QA system.")
    parser.add_argument("--testset", default="data/testset/questions.jsonl")
    args = parser.parse_args()

    service = RAGService()
    cases = load_jsonl(Path(args.testset))
    keyword_scores: list[float] = []
    source_hits = 0
    latencies: list[int] = []

    for case in cases:
        started = time.perf_counter()
        response = service.answer(str(case["question"]))
        elapsed = int((time.perf_counter() - started) * 1000)
        latencies.append(elapsed)

        expected_keywords = [str(item).lower() for item in case.get("expected_keywords", [])]
        answer = response.answer.lower()
        keyword_scores.append(sum(1 for keyword in expected_keywords if keyword in answer) / max(len(expected_keywords), 1))

        expected_sources = [str(item) for item in case.get("expected_sources", [])]
        returned_sources = [source.source for source in response.sources]
        if any(expected in source for expected in expected_sources for source in returned_sources):
            source_hits += 1

    print(
        json.dumps(
            {
                "cases": len(cases),
                "keyword_hit_rate": round(sum(keyword_scores) / max(len(keyword_scores), 1), 4),
                "source_hit_rate": round(source_hits / max(len(cases), 1), 4),
                "avg_latency_ms": round(sum(latencies) / max(len(latencies), 1), 2),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
