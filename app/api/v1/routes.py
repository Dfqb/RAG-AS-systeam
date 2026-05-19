from fastapi import APIRouter, HTTPException

from app.models.schemas import IngestRequest, IngestResponse, QARequest, QAResponse, SearchRequest
from app.rag.service import RAGService


router = APIRouter(prefix="/api/v1", tags=["rag"])
service = RAGService()


@router.post("/ingest", response_model=IngestResponse)
def ingest(request: IngestRequest) -> IngestResponse:
    try:
        return service.ingest(docs_dir=request.docs_dir, rebuild=request.rebuild)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/qa", response_model=QAResponse)
def qa(request: QARequest) -> QAResponse:
    try:
        return service.answer(
            question=request.question,
            top_k=request.top_k,
            score_threshold=request.score_threshold,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/search")
def search(request: SearchRequest) -> dict[str, object]:
    try:
        results = service.search(
            query=request.query,
            top_k=request.top_k,
            score_threshold=request.score_threshold,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"results": results}
