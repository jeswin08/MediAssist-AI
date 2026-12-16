from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    log_query_text: bool = False
    app_env: str = "development"
    database_url: str = (
        "postgresql+psycopg://mediassist:change-me-local-only@localhost:5432/mediassist"
    )
    cors_origins: list[str] = ["http://localhost:5173"]

    jwt_secret: SecretStr = Field(min_length=32)
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_minutes: int = Field(default=30, gt=0)
    upload_dir: Path = Path("storage/uploads")
    max_upload_mb: int = Field(default=5, gt=0)
    seed_password: SecretStr | None = None

    llm_provider: Literal["ollama", "hosted_ollama"] = "ollama"
    llm_api_key: SecretStr | None = None
    ollama_base_url: str = "http://localhost:11434"
    chat_model: str = "llama3.2:3b"
    embed_model: str = "nomic-embed-text"
    embed_dim: int = Field(768, ge=1, le=2000)
    retrieval_top_k: int = Field(5, ge=1, le=20)
    min_similarity: float = Field(0.45, ge=-1, le=1)
    chunk_size: int = Field(800, gt=0)
    chunk_overlap: int = Field(120, ge=0)

    trusted_hosts: list[str] = ["localhost", "127.0.0.1", "testserver"]

    @model_validator(mode="after")
    def validate_config(self) -> Self:
        if self.llm_provider == "hosted_ollama" and (
            not self.llm_api_key or not self.ollama_base_url.startswith("https://")
        ):
            raise ValueError("Hosted Ollama requires HTTPS and a key")
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("Chunk overlap must be smaller than chunk size")
        if self.app_env == "production":
            key = self.jwt_secret.get_secret_value()
            if len(set(key)) < 12 or any(
                word in key.lower()
                for word in (
                    "change-me",
                    "changeme",
                    "placeholder",
                    "your-secret",
                    "example",
                    "password",
                    "default",
                    "0123456789",
                )
            ):
                raise ValueError("Generate a random JWT secret")
            if not self.trusted_hosts or any(
                "*" in h for h in self.trusted_hosts + self.cors_origins
            ):
                raise ValueError("Explicit production hosts and origins required")
        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
