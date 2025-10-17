"""Matchmaking endpoints."""

"""Matchmaking endpoints."""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case, func, literal
from sqlalchemy.orm import Session, aliased

from .. import models, schemas
from ..config import get_settings
from ..dependencies import get_current_user, get_db
from ..services.notifications import notify_match_suggestion

router = APIRouter()


def _build_surface_weight(surface: Optional[models.CourtSurface], preferred_surfaces_field):
    if surface is None:
        return literal(1.0)
    surface_value = surface.value
    return case(
        (
            func.coalesce(preferred_surfaces_field, "").ilike(f"%{surface_value}%"),
            literal(1.0),
        ),
        else_=literal(0.6),
    )


def _build_time_slot_weight(time_slot: Optional[str], available_slots_field):
    if time_slot is None:
        return literal(1.0)
    return case(
        (
            func.coalesce(available_slots_field, "").ilike(f"%{time_slot}%"),
            literal(1.0),
        ),
        else_=literal(0.7),
    )


@router.get("/candidates", response_model=list[schemas.MatchmakingCandidate])
def matchmaking_candidates(
    city: str | None = None,
    rating_range: int = 150,
    surface: models.CourtSurface | None = None,
    exclude_recent_days: int = 14,
    time_slot: str | None = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[schemas.MatchmakingCandidate]:
    """Return opponents near the user's rating in the given city."""
    if current_user.profile is None:
        raise HTTPException(status_code=400, detail="Complete profile before matchmaking")

    if city is None:
        city = current_user.profile.city

    rating_obj = current_user.rating
    if rating_obj is None:
        settings = get_settings()
        current_rating = settings.initial_rating_default
    else:
        current_rating = rating_obj.current_rating

    mp_opponent = aliased(models.MatchParticipant)
    mp_self = aliased(models.MatchParticipant)

    last_match_subquery = (
        db.query(
            mp_opponent.user_id.label("opponent_id"),
            func.max(models.Match.created_at).label("last_played_at"),
        )
        .join(mp_self, mp_opponent.match_id == mp_self.match_id)
        .join(models.Match, mp_opponent.match_id == models.Match.id)
        .filter(mp_self.user_id == current_user.id)
        .filter(mp_opponent.user_id != current_user.id)
        .group_by(mp_opponent.user_id)
        .subquery()
    )

    diff_alias = func.abs(models.Rating.current_rating - current_rating)
    surface_weight = _build_surface_weight(surface, models.Profile.preferred_surfaces)
    time_weight = _build_time_slot_weight(time_slot, models.Profile.available_time_slots)
    recency_weight = case(
        (
            last_match_subquery.c.last_played_at.isnot(None),
            func.least(
                literal(1.0),
                literal(
                    0.4
                    + (func.extract("epoch", func.now() - last_match_subquery.c.last_played_at) / (60 * 60 * 24 * 30))
                ),
            ),
        ),
        else_=literal(1.0),
    )

    score = (
        literal(1.0)
        * (1 - (diff_alias / (rating_range + 1)))
        * surface_weight
        * time_weight
        * recency_weight
    )

    candidate_query = (
        db.query(
            models.User.id.label("user_id"),
            models.Profile.first_name,
            models.Profile.last_name,
            models.Profile.city,
            models.Rating.current_rating.label("rating"),
            diff_alias.label("diff"),
            models.Profile.preferred_surfaces,
            models.Profile.available_time_slots,
            last_match_subquery.c.last_played_at,
            score.label("score"),
        )
        .join(models.Profile, models.Profile.user_id == models.User.id)
        .join(models.Rating, models.Rating.user_id == models.User.id)
        .outerjoin(last_match_subquery, last_match_subquery.c.opponent_id == models.User.id)
        .filter(models.User.id != current_user.id)
        .filter(models.Profile.city == city)
        .filter(diff_alias <= rating_range)
    )

    if surface is not None:
        surface_value = surface.value
        candidate_query = candidate_query.filter(
            func.coalesce(models.Profile.preferred_surfaces, "").ilike(f"%{surface_value}%")
        )

    if time_slot is not None:
        candidate_query = candidate_query.filter(
            func.coalesce(models.Profile.available_time_slots, "").ilike(f"%{time_slot}%")
        )

    if exclude_recent_days > 0:
        cutoff = datetime.utcnow() - timedelta(days=exclude_recent_days)
        recent_opponent = aliased(models.MatchParticipant)
        recent_self = aliased(models.MatchParticipant)
        recent_opponents_subquery = (
            db.query(recent_opponent.user_id)
            .join(recent_self, recent_opponent.match_id == recent_self.match_id)
            .join(models.Match, recent_opponent.match_id == models.Match.id)
            .filter(recent_self.user_id == current_user.id)
            .filter(recent_opponent.user_id != current_user.id)
            .filter(models.Match.created_at >= cutoff)
            .subquery()
        )
        candidate_query = candidate_query.filter(~models.User.id.in_(recent_opponents_subquery))

    candidates = (
        candidate_query.order_by(score.desc(), diff_alias.asc(), models.Rating.current_rating.desc()).limit(25).all()
    )

    results = [
        schemas.MatchmakingCandidate(
            user_id=row.user_id,
            first_name=row.first_name,
            last_name=row.last_name,
            city=row.city,
            rating=row.rating,
            rating_diff=int(row.diff),
            preferred_surfaces=row.preferred_surfaces,
            last_played_at=row.last_played_at,
            available_time_slots=row.available_time_slots,
            score=float(row.score),
        )
        for row in candidates
    ]

    # Notify the current user with top 3 suggestions
    notify_match_suggestion(current_user, results[:3])
    return results
