"""Leaderboard endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, exists, func
from sqlalchemy.orm import Session

from .. import models, schemas
from ..dependencies import get_db

router = APIRouter()


@router.get("/", response_model=list[schemas.LeaderboardEntry])
def leaderboard(
    city: str,
    surface: models.CourtSurface | None = None,
    limit: int = 20,
    db: Session = Depends(get_db),
) -> list[schemas.LeaderboardEntry]:
    """Return leaderboard filtered by city and optional surface."""
    if limit <= 0 or limit > 100:
        raise HTTPException(status_code=400, detail="Limit must be between 1 and 100")

    query = (
        db.query(
            models.User.id.label("user_id"),
            models.Profile.first_name,
            models.Profile.last_name,
            models.Profile.city,
            models.Rating.current_rating.label("rating"),
            func.count(models.RatingHistory.id).label("matches_played"),
        )
        .join(models.Profile, models.Profile.user_id == models.User.id)
        .join(models.Rating, models.Rating.user_id == models.User.id)
        .outerjoin(models.RatingHistory, models.RatingHistory.user_id == models.User.id)
        .filter(models.Profile.city == city)
    )

    if surface is not None:
        surface_filter = (
            db.query(models.MatchParticipant)
            .join(models.Match, models.MatchParticipant.match_id == models.Match.id)
            .filter(models.MatchParticipant.user_id == models.User.id)
            .filter(models.Match.surface == surface)
            .exists()
        )
        query = query.filter(surface_filter)

    rows = (
        query.group_by(
            models.User.id,
            models.Profile.first_name,
            models.Profile.last_name,
            models.Profile.city,
            models.Rating.current_rating,
        )
        .order_by(desc(models.Rating.current_rating))
        .limit(limit)
        .all()
    )

    return [
        schemas.LeaderboardEntry(
            user_id=row.user_id,
            first_name=row.first_name,
            last_name=row.last_name,
            city=row.city,
            rating=row.rating,
            matches_played=row.matches_played,
        )
        for row in rows
    ]
