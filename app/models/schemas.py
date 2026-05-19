import json
from dataclasses import asdict, dataclass

try:
    from pydantic import BaseModel, Field
except ImportError:
    BaseModel = None
    Field = None


if BaseModel is not None:
    class IngestRequest(BaseModel):
        docs_dir: str | None = Field(default=None, description="Directory containing knowledge documents.")
        rebuild: bool = Field(default=True, description="Rebuild the current vector index.")


    class IngestResponse(BaseModel):
        documents: int
        chunks: int
        index_dir: str


    class Source(BaseModel):
        source: str
        page: int | None = None
        chunk_id: str
        score: float
        content: str


    class QARequest(BaseModel):
        question: str = Field(min_length=1)
        top_k: int | None = Field(default=None, ge=1, le=20)
        score_threshold: float | None = Field(default=None, ge=0, le=1)


    class QAResponse(BaseModel):
        answer: str
        sources: list[Source]
        latency_ms: int


    class SearchRequest(BaseModel):
        query: str = Field(min_length=1)
        top_k: int | None = Field(default=None, ge=1, le=20)
        score_threshold: float | None = Field(default=None, ge=0, le=1)
else:
    class Serializable:
        def model_dump_json(self, indent: int | None = None) -> str:
            return json.dumps(asdict(self), ensure_ascii=False, indent=indent)


    @dataclass
    class IngestRequest(Serializable):
        docs_dir: str | None = None
        rebuild: bool = True


    @dataclass
    class IngestResponse(Serializable):
        documents: int
        chunks: int
        index_dir: str


    @dataclass
    class Source(Serializable):
        source: str
        chunk_id: str
        score: float
        content: str
        page: int | None = None


    @dataclass
    class QARequest(Serializable):
        question: str
        top_k: int | None = None
        score_threshold: float | None = None


    @dataclass
    class QAResponse(Serializable):
        answer: str
        sources: list[Source]
        latency_ms: int


    @dataclass
    class SearchRequest(Serializable):
        query: str
        top_k: int | None = None
        score_threshold: float | None = None
