from datetime import date, datetime
from typing import Literal
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, Enum, ForeignKey, Index, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.config import get_settings
from app.core.database import Base


class Row(Base):
    __abstract__ = True
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class User(Row):
    __tablename__ = "users"
    email: Mapped[str] = mapped_column(unique=True, index=True)
    name: Mapped[str]
    hashed_password: Mapped[str]
    role: Mapped[str] = mapped_column(
        Enum("patient", "admin", name="role"), default="patient"
    )
    is_active: Mapped[bool] = mapped_column(default=True)


class Report(Row):
    __tablename__ = "reports"
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    filename: Mapped[str]
    stored_path: Mapped[str]
    content_type: Mapped[str]
    size_bytes: Mapped[int]
    status: Mapped[Literal["uploaded", "processed", "failed"]] = mapped_column(
        default="uploaded"
    )
    failure_reason: Mapped[str | None]
    explanation: Mapped[dict[str, object] | None] = mapped_column(JSONB)


class Department(Row):
    __tablename__ = "departments"
    name: Mapped[str] = mapped_column(unique=True)
    description: Mapped[str]
    keywords: Mapped[str]
    embedding: Mapped[list[float] | None] = mapped_column(
        Vector(get_settings().embed_dim)
    )
    source_title: Mapped[str]
    source_url: Mapped[str]


class Appointment(Row):
    __tablename__ = "appointments"
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    department_id: Mapped[UUID] = mapped_column(ForeignKey("departments.id"))
    department: Mapped[Department] = relationship(lazy="selectin")
    preferred_date: Mapped[date]
    time_window: Mapped[str]
    reason: Mapped[str]
    status: Mapped[Literal["draft", "approved", "cancelled"]] = mapped_column(
        default="draft"
    )
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class KnowledgeSource(Row):
    __tablename__ = "sources"
    title: Mapped[str]
    publisher: Mapped[str]
    url: Mapped[str]
    type: Mapped[str]
    status: Mapped[str] = mapped_column(default="pending")
    stored_path: Mapped[str | None]
    failure_reason: Mapped[str | None]
    chunk_count: Mapped[int] = mapped_column(default=0, server_default="0")
    added_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))


class UsageLog(Row):
    __tablename__ = "usage_logs"
    user_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    query_text: Mapped[str]
    confidence: Mapped[str]
    response_ms: Mapped[int]
    trace: Mapped[dict[str, object] | None] = mapped_column(JSONB)
    flagged: Mapped[bool]


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_id: Mapped[UUID] = mapped_column(
        ForeignKey("sources.id", ondelete="CASCADE"), index=True
    )
    chunk_index: Mapped[int]
    content: Mapped[str]
    embedding: Mapped[list[float]] = mapped_column(Vector(get_settings().embed_dim))
    details: Mapped[dict[str, object]] = mapped_column("metadata", JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    __table_args__ = (
        Index(
            "chunk_cosine",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )


class AuditLog(Row):
    __tablename__ = "audit_logs"
    actor: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    source_id: Mapped[UUID]
    action: Mapped[str]
