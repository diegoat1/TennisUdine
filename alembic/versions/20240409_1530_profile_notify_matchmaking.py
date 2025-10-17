"""Add notify_matchmaking column to profiles."""

from alembic import op
import sqlalchemy as sa


revision = "20240409_1530"
down_revision = "20240409_1345"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "profiles",
        sa.Column("notify_matchmaking", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )
    op.alter_column("profiles", "notify_matchmaking", server_default=None)


def downgrade() -> None:
    op.drop_column("profiles", "notify_matchmaking")
