"""Match lifecycle routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from .. import models, schemas
from ..config import get_settings
from ..dependencies import get_current_user, get_db
from ..services.rating import get_rating_strategy

router = APIRouter()


def _get_match_or_404(db: Session, match_id: int) -> models.Match:
    match = db.get(models.Match, match_id)
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found")
    return match


def _court_suggestions(
    db: Session, city: str, surface: Optional[models.CourtSurface], limit: int
) -> list[tuple[int, str, str, models.CourtSurface, int]]:
    query = (
        db.query(
            models.Court.id.label("court_id"),
            models.Court.name,
            models.Court.city,
            models.Court.surface,
            func.count(models.Match.id).label("matches_hosted"),
        )
        .outerjoin(models.Match, models.Match.court_id == models.Court.id)
        .filter(models.Court.city == city)
    )
    if surface is not None:
        query = query.filter(models.Court.surface == surface)

    results = (
        query.group_by(models.Court.id, models.Court.name, models.Court.city, models.Court.surface)
        .order_by(func.count(models.Match.id).desc(), models.Court.name.asc())
        .limit(limit)
        .all()
    )

    if not results and surface is not None:
        # fallback without surface filter
        results = (
            db.query(
                models.Court.id.label("court_id"),
                models.Court.name,
                models.Court.city,
                models.Court.surface,
                func.count(models.Match.id).label("matches_hosted"),
            )
            .outerjoin(models.Match, models.Match.court_id == models.Court.id)
            .filter(models.Court.city == city)
            .group_by(models.Court.id, models.Court.name, models.Court.city, models.Court.surface)
            .order_by(func.count(models.Match.id).desc(), models.Court.name.asc())
            .limit(limit)
            .all()
        )
    return results


@router.post("/", response_model=schemas.MatchRead, status_code=status.HTTP_201_CREATED)
def create_match(
    payload: schemas.MatchCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> models.Match:
    """Create a new match invitation."""
    if payload.opponent_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot challenge yourself")

    opponent = db.get(models.User, payload.opponent_id)
    if opponent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opponent not found")

    profile_city = current_user.profile.city if current_user.profile else None
    city = (payload.city or "").strip() or profile_city
    if not city:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="City is required")

    surface = payload.surface
    court: Optional[models.Court] = None
    if payload.court_id is not None:
        court = db.get(models.Court, payload.court_id)
        if court is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Court not found")
        if court.city != city:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Court is not in the specified city")
        if surface is None:
            surface = court.surface
    else:
        suggestion = _court_suggestions(db, city, surface, limit=1)
        if suggestion:
            court_id, _, _, court_surface, _ = suggestion[0]
            court = db.get(models.Court, court_id)
            if surface is None:
                surface = court_surface

    match = models.Match(
        creator_id=current_user.id,
        court_id=court.id if court else None,
        city=city,
        surface=surface,
        scheduled_at=payload.scheduled_at,
        status=models.MatchStatus.pending,
        notes=payload.notes,
    )
    db.add(match)
    db.flush()

    creator_participant = models.MatchParticipant(
        match_id=match.id,
        user_id=current_user.id,
        is_creator=True,
        has_accepted=True,
    )
    opponent_participant = models.MatchParticipant(
        match_id=match.id,
        user_id=payload.opponent_id,
        is_creator=False,
    )

    db.add_all([creator_participant, opponent_participant])
    db.commit()
    db.refresh(match)
    return match


@router.get("/", response_model=list[schemas.MatchRead])
def list_my_matches(
    current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[models.Match]:
    """List matches for the current user."""
    matches = (
        db.query(models.Match)
        .join(models.MatchParticipant)
        .filter(models.MatchParticipant.user_id == current_user.id)
        .order_by(models.Match.created_at.desc())
        .all()
    )
    return matches


@router.get("/court-suggestions", response_model=list[schemas.CourtSuggestion])
def court_suggestions(
    city: str | None = None,
    surface: models.CourtSurface | None = None,
    limit: int = 5,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[schemas.CourtSuggestion]:
    """Return popular courts for the given city and optional surface."""
    limit = max(1, min(limit, 20))
    if city:
        city = city.strip()
    if not city:
        if current_user.profile is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="City is required")
        city = current_user.profile.city

    results = _court_suggestions(db, city, surface, limit)
    return [
        schemas.CourtSuggestion(
            court_id=row.court_id,
            name=row.name,
            city=row.city,
            surface=row.surface,
            matches_hosted=row.matches_hosted,
        )
        for row in results
    ]


@router.get("/{match_id}", response_model=schemas.MatchRead)
def get_match(
    match_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)
) -> models.Match:
    """Return single match if the user participates."""
    match = _get_match_or_404(db, match_id)
    if current_user.id not in {p.user_id for p in match.participants}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not part of this match")
    return match


@router.post("/{match_id}/accept", response_model=schemas.MatchRead)
def accept_match(
    match_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> models.Match:
    """Accept an incoming match invitation."""
    match = _get_match_or_404(db, match_id)
    participant = next((p for p in match.participants if p.user_id == current_user.id), None)
    if participant is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not part of this match")

    if participant.has_accepted:
        return match

    participant.has_accepted = True

    if all(p.has_accepted for p in match.participants):
        match.status = models.MatchStatus.accepted

    db.commit()
    db.refresh(match)
    return match


@router.post("/{match_id}/report", response_model=schemas.MatchRead)
def report_match_result(
    match_id: int,
    payload: schemas.MatchReport,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> models.Match:
    """Report match result for confirmation."""
    match = _get_match_or_404(db, match_id)
    if match.status != models.MatchStatus.accepted:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Match is not ready for reporting")

    participant = next((p for p in match.participants if p.user_id == current_user.id), None)
    if participant is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not part of this match")

    if payload.winner_id not in {p.user_id for p in match.participants}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Winner must be a participant")

    match.winner_id = payload.winner_id
    match.reported_score = payload.score
    match.reported_by_id = current_user.id
    match.status = models.MatchStatus.reported
    participant.reported_score = payload.score

    db.commit()
    db.refresh(match)
    return match


@router.post("/{match_id}/confirm", response_model=schemas.MatchRead)
def confirm_match_result(
    match_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> models.Match:
    """Confirm and finalize a reported match result."""
    match = _get_match_or_404(db, match_id)
    if match.status != models.MatchStatus.reported:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Match is not awaiting confirmation")

    if match.winner_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reported match is missing a winner")

    participant = next((p for p in match.participants if p.user_id == current_user.id), None)
    if participant is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not part of this match")

    if match.reported_by_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Reporter cannot confirm their own result"
        )

    participant.has_confirmed = True
    participant.reported_score = match.reported_score
    match.confirmed_by_id = current_user.id
    match.status = models.MatchStatus.completed

    settings = get_settings()
    try:
        algorithm = models.RatingAlgorithm(settings.rating_algorithm)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Invalid rating algorithm") from exc

    strategy = get_rating_strategy(algorithm)

    try:
        list(strategy.update(db, match, match.winner_id))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    db.commit()
    db.refresh(match)
    return match
