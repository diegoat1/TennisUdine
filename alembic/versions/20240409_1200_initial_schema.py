"""Initial schema for Tennis Udine."""

from alembic import op
import sqlalchemy as sa


revision = "20240409_1200"
down_revision = None
branch_labels = None
depends_on = None


matchstatus_enum = sa.Enum(
    "pending", "accepted", "reported", "completed", "cancelled", name="matchstatus"
)
ratingalgorithm_enum = sa.Enum("elo", "glicko2", name="ratingalgorithm")
playinghand_enum = sa.Enum("right", "left", "ambidextrous", name="playinghand")
courtsurface_enum = sa.Enum("clay", "hard", "grass", "carpet", "other", name="courtsurface")


def upgrade() -> None:
    # Los tipos ENUM se crearán automáticamente con las tablas
    # No es necesario crearlos explícitamente ya que checkfirst no funciona correctamente

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("now()")),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index("ix_users_id", "users", ["id"], unique=False)
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("first_name", sa.String(length=120), nullable=False),
        sa.Column("last_name", sa.String(length=120), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("playing_hand", playinghand_enum, nullable=False, server_default=sa.text("'right'")),
        sa.Column("bio", sa.String(length=500)),
        sa.Column("preferred_surfaces", sa.String(length=120)),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("user_id"),
    )

    op.create_table(
        "ratings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("current_rating", sa.Integer(), nullable=False, server_default=sa.text("1200")),
        sa.Column("rating_deviation", sa.Float()),
        sa.Column("volatility", sa.Float()),
        sa.Column("algorithm", ratingalgorithm_enum, nullable=False, server_default=sa.text("'elo'")),
        sa.Column("k_factor", sa.Integer()),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("user_id"),
    )

    op.create_table(
        "courts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("address", sa.String(length=255)),
        sa.Column("surface", courtsurface_enum, nullable=False, server_default=sa.text("'clay'")),
        sa.Column("is_indoor", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_by_id", sa.Integer()),
        sa.Column("latitude", sa.Numeric(9, 6)),
        sa.Column("longitude", sa.Numeric(9, 6)),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["created_by_id"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_courts_city", "courts", ["city"], unique=False)

    op.create_table(
        "matches",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("creator_id", sa.Integer()),
        sa.Column("court_id", sa.Integer()),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("surface", courtsurface_enum),
        sa.Column("scheduled_at", sa.DateTime()),
        sa.Column(
            "status",
            matchstatus_enum,
            nullable=False,
            server_default=sa.text("'pending'"),
        ),
        sa.Column("reported_by_id", sa.Integer()),
        sa.Column("confirmed_by_id", sa.Integer()),
        sa.Column("winner_id", sa.Integer()),
        sa.Column("reported_score", sa.String(length=120)),
        sa.Column("notes", sa.String(length=255)),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["confirmed_by_id"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["court_id"], ["courts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["creator_id"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["reported_by_id"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["winner_id"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_matches_city", "matches", ["city"], unique=False)

    op.create_table(
        "match_participants",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("match_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("is_creator", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("has_accepted", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("has_confirmed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("reported_score", sa.String(length=120)),
        sa.ForeignKeyConstraint(["match_id"], ["matches.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("match_id", "user_id", name="uq_match_participant"),
    )

    op.create_table(
        "rating_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("rating_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("match_id", sa.Integer()),
        sa.Column("old_rating", sa.Integer(), nullable=False),
        sa.Column("new_rating", sa.Integer(), nullable=False),
        sa.Column("rating_delta", sa.Integer(), nullable=False),
        sa.Column("k_factor", sa.Integer(), nullable=False),
        sa.Column("algorithm", ratingalgorithm_enum, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["match_id"], ["matches.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["rating_id"], ["ratings.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )


def downgrade() -> None:
    op.drop_table("rating_history")
    op.drop_table("match_participants")
    op.drop_index("ix_matches_city", table_name="matches")
    op.drop_table("matches")
    op.drop_index("ix_courts_city", table_name="courts")
    op.drop_table("courts")
    op.drop_table("ratings")
    op.drop_table("profiles")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")

    # Los tipos ENUM se eliminan automáticamente con las tablas
