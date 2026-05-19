import os
from pathlib import Path

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ImportError:
    BaseSettings = None
    SettingsConfigDict = None


def _load_env_file(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.strip().startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


if BaseSettings is not None:
    class Settings(BaseSettings):
        app_name: str = "RAG Enterprise QA"
        docs_dir: Path = Path("data/docs")
        index_dir: Path = Path("storage/index")
        vector_backend: str = "faiss"
        embedding_provider: str = "hash"
        llm_provider: str = "extractive"
        openai_api_key: str | None = None
        openai_base_url: str | None = None
        openai_chat_model: str = "gpt-4o-mini"
        openai_embedding_model: str = "text-embedding-3-small"
        chunk_size: int = 800
        chunk_overlap: int = 120
        default_top_k: int = 5
        default_score_threshold: float = 0.2

        model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
else:
    class Settings:
        def __init__(self) -> None:
            _load_env_file()
            self.app_name = os.getenv("APP_NAME", "RAG Enterprise QA")
            self.docs_dir = Path(os.getenv("DOCS_DIR", "data/docs"))
            self.index_dir = Path(os.getenv("INDEX_DIR", "storage/index"))
            self.vector_backend = os.getenv("VECTOR_BACKEND", "faiss")
            self.embedding_provider = os.getenv("EMBEDDING_PROVIDER", "hash")
            self.llm_provider = os.getenv("LLM_PROVIDER", "extractive")
            self.openai_api_key = os.getenv("OPENAI_API_KEY") or None
            self.openai_base_url = os.getenv("OPENAI_BASE_URL") or None
            self.openai_chat_model = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
            self.openai_embedding_model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
            self.chunk_size = int(os.getenv("CHUNK_SIZE", "800"))
            self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "120"))
            self.default_top_k = int(os.getenv("DEFAULT_TOP_K", "5"))
            self.default_score_threshold = float(os.getenv("DEFAULT_SCORE_THRESHOLD", "0.2"))


settings = Settings()
