"""Add Glicko-2 specific fields to rating history."""

from alembic import op
import sqlalchemy as sa


revision = "20240409_1315"
down_revision = "20240409_1200"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("rating_history", "k_factor", existing_type=sa.Integer(), nullable=True)
    op.add_column("rating_history", sa.Column("old_rating_deviation", sa.Float(), nullable=True))
    op.add_column("rating_history", sa.Column("new_rating_deviation", sa.Float(), nullable=True))
    op.add_column("rating_history", sa.Column("old_volatility", sa.Float(), nullable=True))
    op.add_column("rating_history", sa.Column("new_volatility", sa.Float(), nullable=True))


def downgrade() -> None:
    op.drop_column("rating_history", "new_volatility")
    op.drop_column("rating_history", "old_volatility")
    op.drop_column("rating_history", "new_rating_deviation")
    op.drop_column("rating_history", "old_rating_deviation")
    op.execute("UPDATE rating_history SET k_factor = 0 WHERE k_factor IS NULL")
    op.alter_column("rating_history", "k_factor", existing_type=sa.Integer(), nullable=False)
