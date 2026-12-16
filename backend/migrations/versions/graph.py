import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import JSONB

from app.core.config import get_settings

revision = "graph"
down_revision = "reports"


def upgrade() -> None:
    op.add_column(
        "departments", sa.Column("embedding", Vector(get_settings().embed_dim))
    )
    op.add_column("usage_logs", sa.Column("trace", JSONB))


def downgrade() -> None:
    op.drop_column("departments", "embedding")
    op.drop_column("usage_logs", "trace")
