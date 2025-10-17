"""Add available_time_slots to profiles."""

from alembic import op
import sqlalchemy as sa


revision = "20240409_1345"
down_revision = "20240409_1315"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("profiles", sa.Column("available_time_slots", sa.String(length=120), nullable=True))


def downgrade() -> None:
    op.drop_column("profiles", "available_time_slots")
