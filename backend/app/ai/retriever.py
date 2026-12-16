from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import KnowledgeChunk as Chunk
from app.models import KnowledgeSource
from app.schemas import Citation

from .llm import cfg, embed


@dataclass
class Hit:
    id: int
    content: str
    score: float
    citation: Citation
    page: int = 1


def retrieve(db: Session, question: str) -> list[Hit]:
    vector = embed([question], query=True)[0]
    distance = Chunk.embedding.cosine_distance(vector)
    stmt = (
        select(Chunk, distance)
        .join(KnowledgeSource)
        .where(KnowledgeSource.status == "indexed")
        .order_by(distance)
        .limit(cfg.retrieval_top_k)
    )
    return [
        Hit(
            i,
            row.content,
            1 - d,
            Citation(**row.details, snippet=row.content[:300]),
            int(str(row.details["page"])),
        )
        for i, (row, d) in enumerate(db.execute(stmt), 1)
        if 1 - d >= cfg.min_similarity
    ]
