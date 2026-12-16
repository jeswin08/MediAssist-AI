import sqlalchemy as sa
from alembic import op

revision = "reports"
down_revision = "rag"


def upgrade() -> None:
    op.add_column("reports", sa.Column("failure_reason", sa.String()))


def downgrade() -> None:
    op.drop_column("reports", "failure_reason")
