"""User-related routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..dependencies import get_current_user, get_db

router = APIRouter()


@router.get("/me", response_model=schemas.UserDetail)
def read_current_user(
    current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)
) -> schemas.UserDetail:
    """Return the authenticated user."""
    db.refresh(current_user, attribute_names=["profile", "rating"])
    return current_user


@router.get("/me/rating-history", response_model=list[schemas.RatingHistoryRead])
def read_my_rating_history(
    limit: int = 10,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[schemas.RatingHistoryRead]:
    """Return recent rating history entries for the authenticated user."""
    limit = max(1, min(limit, 50))
    histories = (
        db.query(models.RatingHistory)
        .filter(models.RatingHistory.user_id == current_user.id)
        .order_by(models.RatingHistory.created_at.desc())
        .limit(limit)
        .all()
    )
    return histories
