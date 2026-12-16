from functools import lru_cache
from typing import TypeVar

import httpx
from langchain_core.embeddings import Embeddings
from langchain_core.exceptions import OutputParserException
from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama, OllamaEmbeddings
from ollama import ResponseError
from pydantic import BaseModel, ValidationError

from app.core.config import get_settings

cfg = get_settings()
T = TypeVar("T", bound=BaseModel)


class Unavailable(RuntimeError):
    pass


errors = (httpx.HTTPError, ConnectionError, ResponseError, TimeoutError)


def headers() -> dict[str, str]:
    if cfg.llm_provider == "hosted_ollama" and cfg.llm_api_key:
        return {"Authorization": "Bearer " + cfg.llm_api_key.get_secret_value()}
    return {}


@lru_cache
def provider() -> tuple[BaseChatModel, Embeddings]:
    if cfg.llm_provider in ("ollama", "hosted_ollama"):
        opts = {
            "base_url": cfg.ollama_base_url,
            "client_kwargs": {"timeout": 60, "trust_env": False, "headers": headers()},
        }
        return ChatOllama(
            model=cfg.chat_model, temperature=0, num_predict=512, **opts
        ), OllamaEmbeddings(model=cfg.embed_model, **opts)
    raise Unavailable()


def embed(texts: list[str], query: bool = False) -> list[list[float]]:
    try:
        engine = provider()[1]
        vectors = (
            [engine.embed_query("search_query: " + texts[0])]
            if query
            else engine.embed_documents(["search_document: " + t for t in texts])
        )
        if len(vectors) != len(texts) or any(len(v) != cfg.embed_dim for v in vectors):
            raise Unavailable()
        return vectors
    except errors as exc:
        raise Unavailable() from exc


def generate(schema: type[T], system: str, data: str) -> T | None:
    try:
        value = (
            provider()[0]
            .with_structured_output(schema, method="json_schema")
            .invoke([("system", system), ("human", data)])
        )
        return schema.model_validate(value) if value else None
    except (ValidationError, OutputParserException):
        return None
    except errors as exc:
        raise Unavailable() from exc


def health() -> dict[str, bool]:
    status = {"ollama": False, "chat": False, "embeddings": False}
    try:
        with httpx.Client(
            base_url=cfg.ollama_base_url, timeout=4, trust_env=False, headers=headers()
        ) as client:
            status["ollama"] = client.get("/api/tags").is_success
            for key, name in [
                ("chat", cfg.chat_model),
                ("embeddings", cfg.embed_model),
            ]:
                status[key] = client.post("/api/show", json={"model": name}).is_success
    except errors:
        pass
    return status
