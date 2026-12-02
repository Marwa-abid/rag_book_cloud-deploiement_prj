
from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Configuration de ChromaDB et du livre
    chroma_path: Path = Path("chroma_db")
    book_path: Path = Path("data/livre.pdf")
    collection_name: str = "book"

    # Modèle d'embeddings
    embedding_model: str = "paraphrase-multilingual-MiniLM-L12-v2"

    # Découpage documentaire
    chunk_size: int = Field(default=800, gt=0)
    chunk_overlap: int = Field(default=120, ge=0)

    # Recherche sémantique
    top_k: int = Field(default=8, gt=0)
    min_score: float = Field(default=0.25, ge=-1.0, le=1.0)

    # Configuration du LLM
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str | None = None
    llm_temperature: float = Field(default=0.2, ge=0.0, le=2.0)

    # Ollama
    ollama_base_url: str = "http://localhost:11434"

    # Frontend
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @model_validator(mode="after")
    def validate_chunk_overlap(self) -> "Settings":
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError(
                "CHUNK_OVERLAP must be smaller than CHUNK_SIZE"
            )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
