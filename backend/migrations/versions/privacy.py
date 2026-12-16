import sqlalchemy as sa
from alembic import op

revision = "privacy"
down_revision = "graph"


def upgrade() -> None:
    op.alter_column("sources", "added_by", nullable=True)
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.UUID, primary_key=True),
        sa.Column("actor", sa.UUID, sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("action", sa.String, nullable=False),
        sa.Column("source_id", sa.UUID, nullable=False),
        *[
            sa.Column(
                k,
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            )
            for k in ("created_at", "updated_at")
        ],
    )


def downgrade() -> None:
    if op.get_bind().scalar(
        sa.text("select count(*) from sources where added_by is null")
    ):
        raise RuntimeError("Assign sources before downgrade")
    op.drop_table("audit_logs")
    op.alter_column("sources", "added_by", nullable=False)
