"""Pydantic schemas shared across the API."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field

from .models import CourtSurface, MatchStatus, PlayingHand, RatingAlgorithm


class Token(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str


class TokenData(BaseModel):
    user_id: int


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class ProfileBase(BaseModel):
    first_name: str
    last_name: str
    city: str
    playing_hand: PlayingHand = PlayingHand.right
    bio: Optional[str] = None
    preferred_surfaces: Optional[str] = None
    available_time_slots: Optional[str] = None
    notify_matchmaking: bool = True


class ProfileCreate(ProfileBase):
    pass


class ProfileRead(ProfileBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=8)
    first_name: str
    last_name: str
    city: str
    playing_hand: PlayingHand = PlayingHand.right
    initial_rating: int = Field(default=1200, ge=200, le=3000)
    preferred_surfaces: Optional[str] = None
    available_time_slots: Optional[str] = None
    notify_matchmaking: bool = True


class UserRead(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    profile: Optional[ProfileRead] = None

    class Config:
        orm_mode = True


class RatingRead(BaseModel):
    id: int
    current_rating: int
    rating_deviation: Optional[float] = None
    volatility: Optional[float] = None
    algorithm: RatingAlgorithm
    k_factor: Optional[int] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class UserDetail(UserRead):
    rating: Optional[RatingRead] = None


class CourtBase(BaseModel):
    name: str
    city: str
    address: Optional[str] = None
    surface: CourtSurface = CourtSurface.clay
    is_indoor: bool = False
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class CourtCreate(CourtBase):
    pass


class CourtRead(CourtBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class CourtSuggestion(BaseModel):
    court_id: int
    name: str
    city: str
    surface: CourtSurface
    matches_hosted: int


class MatchParticipantBase(BaseModel):
    user_id: int


class MatchParticipantRead(BaseModel):
    id: int
    user_id: int
    is_creator: bool
    has_accepted: bool
    has_confirmed: bool
    reported_score: Optional[str] = None

    class Config:
        orm_mode = True


class MatchBase(BaseModel):
    court_id: Optional[int] = None
    city: str
    surface: Optional[CourtSurface] = None
    scheduled_at: Optional[datetime] = None
    notes: Optional[str] = None


class MatchCreate(MatchBase):
    opponent_id: int


class MatchReport(BaseModel):
    winner_id: int
    score: str


class MatchRead(MatchBase):
    id: int
    winner_id: Optional[int] = None
    creator_id: Optional[int] = None
    reported_by_id: Optional[int] = None
    confirmed_by_id: Optional[int] = None
    status: MatchStatus
    reported_score: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    participants: List[MatchParticipantRead]

    class Config:
        orm_mode = True


class RatingHistoryRead(BaseModel):
    id: int
    user_id: int
    match_id: Optional[int]
    old_rating: int
    new_rating: int
    rating_delta: int
    k_factor: Optional[int] = None
    old_rating_deviation: Optional[float] = None
    new_rating_deviation: Optional[float] = None
    old_volatility: Optional[float] = None
    new_volatility: Optional[float] = None
    algorithm: RatingAlgorithm
    created_at: datetime

    class Config:
        orm_mode = True


class QuestionnaireAnswer(BaseModel):
    band: int = Field(ge=1, le=5)


class QuestionnaireResult(BaseModel):
    initial_rating: int
    band: int


class LeaderboardEntry(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    city: str
    rating: int
    matches_played: int


class MatchmakingCandidate(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    city: str
    rating: int
    rating_diff: int
    preferred_surfaces: Optional[str] = None
    last_played_at: Optional[datetime] = None
    available_time_slots: Optional[str] = None
    score: Optional[float] = None
