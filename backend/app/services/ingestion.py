import re
from pathlib import Path
from uuid import UUID

from langchain_text_splitters import RecursiveCharacterTextSplitter
from sqlalchemy import delete

from app.ai.llm import Unavailable, cfg, embed
from app.core.database import SessionLocal
from app.models import KnowledgeChunk, KnowledgeSource

from .documents import pages
from .public_url import fetch


def split(text: str) -> list[str]:
    clean = re.sub(r"\s+", " ", text.replace("\x00", " ")).strip()
    return RecursiveCharacterTextSplitter(
        chunk_size=cfg.chunk_size, chunk_overlap=cfg.chunk_overlap
    ).split_text(clean)


def ingest(id: UUID) -> bool:
    with SessionLocal() as db:
        row = db.get(KnowledgeSource, id)
        if not row:
            return False
        row.status = "pending"
        row.failure_reason = None
        db.commit()
        reason = (
            "Could not extract readable content. Check format, public address and size."
        )
        try:
            if row.stored_path:
                path = Path(row.stored_path)
                texts = pages(path.read_bytes(), path.suffix)
            else:
                texts = [fetch(row.url)]
            parts = [
                (page, text)
                for page, body in enumerate(texts, 1)
                for text in split(body)
            ]
            if not 0 < len(parts) <= 500:
                raise ValueError()
            items = []
            for i in range(0, len(parts), 16):
                group = parts[i : i + 16]
                vectors = embed([row.title + " " + text for _, text in group])
                for (page, text), vector in zip(group, vectors, strict=True):
                    items.append(
                        KnowledgeChunk(
                            source_id=id,
                            chunk_index=len(items),
                            content=text,
                            embedding=vector,
                            details=dict(
                                title=row.title,
                                publisher=row.publisher,
                                url=row.url,
                                page=page,
                            ),
                        )
                    )
            db.refresh(row, with_for_update=True)
            db.execute(delete(KnowledgeChunk).filter_by(source_id=id))
            db.add_all(items)
            row.chunk_count = len(items)
            row.status = "indexed"
            db.commit()
            return True
        except Unavailable:
            reason = "Embedding unavailable or dimension mismatch"
        except Exception:
            pass
        db.rollback()
        if row := db.get(KnowledgeSource, id):
            row.status = "failed"
            row.failure_reason = reason
            db.commit()
        return False
