"""Initial questionnaire endpoints for assigning starting rating."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..config import get_settings
from ..dependencies import get_current_user, get_db

router = APIRouter()


def band_to_rating(band: int) -> int:
    settings = get_settings()
    midpoint = settings.initial_rating_default
    step = settings.initial_rating_band_step
    offsets = {1: -2, 2: -1, 3: 0, 4: 1, 5: 2}
    multiplier = offsets.get(band, 0)
    return max(200, midpoint + multiplier * step)


@router.post("/", response_model=schemas.QuestionnaireResult)
def submit_questionnaire(
    payload: schemas.QuestionnaireAnswer,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> schemas.QuestionnaireResult:
    """Assign an initial rating band for the user."""
    rating_value = band_to_rating(payload.band)
    settings = get_settings()
    algorithm = models.RatingAlgorithm(settings.rating_algorithm)

    rating = current_user.rating
    if rating is None:
        rating = models.Rating(
            user_id=current_user.id,
            current_rating=rating_value,
            algorithm=algorithm,
            rating_deviation=(
                settings.glicko_default_rating_deviation if algorithm == models.RatingAlgorithm.glicko2 else None
            ),
            volatility=(
                settings.glicko_default_volatility if algorithm == models.RatingAlgorithm.glicko2 else None
            ),
        )
        db.add(rating)
    else:
        rating.current_rating = rating_value
        rating.algorithm = algorithm
        if algorithm == models.RatingAlgorithm.glicko2:
            if rating.rating_deviation is None:
                rating.rating_deviation = settings.glicko_default_rating_deviation
            if rating.volatility is None:
                rating.volatility = settings.glicko_default_volatility

    db.commit()

    return schemas.QuestionnaireResult(initial_rating=rating_value, band=payload.band)
