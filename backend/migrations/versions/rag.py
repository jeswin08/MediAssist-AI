"""Source indexing"""

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import JSONB

from app.core.config import get_settings

revision = "rag"
down_revision = "028a9716327d"


def upgrade() -> None:
    op.add_column("sources", sa.Column("stored_path", sa.String()))
    op.add_column("sources", sa.Column("failure_reason", sa.String()))
    op.add_column(
        "sources",
        sa.Column("chunk_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.execute(
        "UPDATE sources SET status='failed', failure_reason='Not yet indexed' WHERE status='active'"
    )
    op.create_table(
        "knowledge_chunks",
        sa.Column("id", sa.UUID, primary_key=True),
        sa.Column(
            "source_id",
            sa.UUID,
            sa.ForeignKey("sources.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("chunk_index", sa.Integer, nullable=False),
        sa.Column("content", sa.String, nullable=False),
        sa.Column("embedding", Vector(get_settings().embed_dim), nullable=False),
        sa.Column("metadata", JSONB, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        "chunk_cosine",
        "knowledge_chunks",
        ["embedding"],
        postgresql_using="hnsw",
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )


def downgrade() -> None:
    op.drop_table("knowledge_chunks")
    for col in ("stored_path", "failure_reason", "chunk_count"):
        op.drop_column("sources", col)
