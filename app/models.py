"""SQLAlchemy models for the TennisUdine domain."""

from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class MatchStatus(str, enum.Enum):
    """Match lifecycle states."""

    pending = "pending"  # waiting for opponent acceptance
    accepted = "accepted"  # opponent accepted, waiting to play/report
    reported = "reported"  # score reported, waiting for confirmation
    completed = "completed"  # final confirmation and rating applied
    cancelled = "cancelled"


class RatingAlgorithm(str, enum.Enum):
    """Supported rating algorithms."""

    elo = "elo"
    glicko2 = "glicko2"


class PlayingHand(str, enum.Enum):
    """Dominant playing hand."""

    right = "right"
    left = "left"
    ambidextrous = "ambidextrous"


class CourtSurface(str, enum.Enum):
    """Court surface types."""

    clay = "clay"
    hard = "hard"
    grass = "grass"
    carpet = "carpet"
    other = "other"


class User(Base):
    """Application user with authentication credentials."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    profile: Mapped["Profile"] = relationship(back_populates="user", uselist=False)
    rating: Mapped["Rating"] = relationship(back_populates="user", uselist=False)
    match_participations: Mapped[list["MatchParticipant"]] = relationship(back_populates="user")


class Profile(Base):
    """Extended profile data."""

    __tablename__ = "profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(120), nullable=False)
    last_name: Mapped[str] = mapped_column(String(120), nullable=False)
    city: Mapped[str] = mapped_column(String(120), nullable=False)
    playing_hand: Mapped[PlayingHand] = mapped_column(Enum(PlayingHand), default=PlayingHand.right, nullable=False)
    bio: Mapped[Optional[str]] = mapped_column(String(500))
    preferred_surfaces: Mapped[Optional[str]] = mapped_column(String(120))
    available_time_slots: Mapped[Optional[str]] = mapped_column(String(120))
    notify_matchmaking: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    user: Mapped[User] = relationship(back_populates="profile")


class Rating(Base):
    """Active player rating snapshot."""

    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    current_rating: Mapped[int] = mapped_column(Integer, nullable=False, default=1200)
    rating_deviation: Mapped[Optional[float]] = mapped_column(Float)
    volatility: Mapped[Optional[float]] = mapped_column(Float)
    algorithm: Mapped[RatingAlgorithm] = mapped_column(
        Enum(RatingAlgorithm), nullable=False, default=RatingAlgorithm.elo
    )
    k_factor: Mapped[Optional[int]] = mapped_column(Integer)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user: Mapped[User] = relationship(back_populates="rating")
    history: Mapped[list["RatingHistory"]] = relationship(back_populates="rating", cascade="all, delete-orphan")


class Court(Base):
    """Community-maintained tennis courts."""

    __tablename__ = "courts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    city: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    address: Mapped[Optional[str]] = mapped_column(String(255))
    surface: Mapped[CourtSurface] = mapped_column(Enum(CourtSurface), default=CourtSurface.clay, nullable=False)
    is_indoor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    latitude: Mapped[Optional[Numeric]] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Optional[Numeric]] = mapped_column(Numeric(9, 6))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    created_by: Mapped[Optional[User]] = relationship()
    matches: Mapped[list["Match"]] = relationship(back_populates="court")


class Match(Base):
    """Match with participants and lifecycle tracking."""

    __tablename__ = "matches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    creator_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    court_id: Mapped[Optional[int]] = mapped_column(ForeignKey("courts.id", ondelete="SET NULL"))
    city: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    surface: Mapped[Optional[CourtSurface]] = mapped_column(Enum(CourtSurface))
    scheduled_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[MatchStatus] = mapped_column(Enum(MatchStatus), default=MatchStatus.pending, nullable=False)
    reported_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    confirmed_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    winner_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    reported_score: Mapped[Optional[str]] = mapped_column(String(120))
    notes: Mapped[Optional[str]] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    creator: Mapped[Optional[User]] = relationship(foreign_keys=[creator_id])
    reported_by: Mapped[Optional[User]] = relationship(foreign_keys=[reported_by_id])
    confirmed_by: Mapped[Optional[User]] = relationship(foreign_keys=[confirmed_by_id])
    winner: Mapped[Optional[User]] = relationship(foreign_keys=[winner_id])
    court: Mapped[Optional[Court]] = relationship(back_populates="matches")
    participants: Mapped[list["MatchParticipant"]] = relationship(
        back_populates="match", cascade="all, delete-orphan"
    )
    rating_changes: Mapped[list["RatingHistory"]] = relationship(back_populates="match")


class MatchParticipant(Base):
    """Participants in a match with acceptance/confirmation flags."""

    __tablename__ = "match_participants"
    __table_args__ = (UniqueConstraint("match_id", "user_id", name="uq_match_participant"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    match_id: Mapped[int] = mapped_column(ForeignKey("matches.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    is_creator: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_accepted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reported_score: Mapped[Optional[str]] = mapped_column(String(120))

    user: Mapped[User] = relationship(back_populates="match_participations")
    match: Mapped[Match] = relationship(back_populates="participants")


class RatingHistory(Base):
    """Audit trail of rating updates from matches."""

    __tablename__ = "rating_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rating_id: Mapped[int] = mapped_column(ForeignKey("ratings.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    match_id: Mapped[int] = mapped_column(ForeignKey("matches.id", ondelete="SET NULL"))
    old_rating: Mapped[int] = mapped_column(Integer, nullable=False)
    new_rating: Mapped[int] = mapped_column(Integer, nullable=False)
    rating_delta: Mapped[int] = mapped_column(Integer, nullable=False)
    k_factor: Mapped[Optional[int]] = mapped_column(Integer)
    old_rating_deviation: Mapped[Optional[float]] = mapped_column(Float)
    new_rating_deviation: Mapped[Optional[float]] = mapped_column(Float)
    old_volatility: Mapped[Optional[float]] = mapped_column(Float)
    new_volatility: Mapped[Optional[float]] = mapped_column(Float)
    algorithm: Mapped[RatingAlgorithm] = mapped_column(Enum(RatingAlgorithm), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    rating: Mapped[Rating] = relationship(back_populates="history")
    match: Mapped[Optional[Match]] = relationship(back_populates="rating_changes")
