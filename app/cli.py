"""Command-line helpers for Tennis Udine maintenance tasks."""

from __future__ import annotations

import argparse
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import get_settings
from .database import SessionLocal
from .services.rating import get_rating_strategy
from . import models
from .database import Base

logger = logging.getLogger(__name__)


def recalc_ratings(algorithm: str | None = None) -> None:
    """Recalculate ratings for all completed matches using the chosen algorithm."""
    settings = get_settings()
    target_algorithm = models.RatingAlgorithm(algorithm or settings.rating_algorithm)
    strategy = get_rating_strategy(target_algorithm)

    with SessionLocal() as session:
        _recalc_ratings_for_session(session, strategy, target_algorithm)


def _recalc_ratings_for_session(
    session: Session, strategy, algorithm: models.RatingAlgorithm
) -> None:
    logger.info("Recalculating ratings with %s", algorithm)

    bind = session.get_bind()
    if bind is not None:
        Base.metadata.create_all(bind=bind)

    # Reset rating snapshots
    players = session.execute(select(models.Rating)).scalars().all()
    for rating in players:
        rating.current_rating = get_settings().initial_rating_default
        rating.k_factor = None
        rating.rating_deviation = (
            get_settings().glicko_default_rating_deviation if algorithm == models.RatingAlgorithm.glicko2 else None
        )
        rating.volatility = (
            get_settings().glicko_default_volatility if algorithm == models.RatingAlgorithm.glicko2 else None
        )

    session.query(models.RatingHistory).delete()
    session.commit()

    matches = (
        session.query(models.Match)
        .filter(models.Match.status == models.MatchStatus.completed)
        .order_by(models.Match.created_at)
        .all()
    )

    for match in matches:
        if match.winner_id is None:
            continue
        strategy.update(session, match, match.winner_id)
        session.commit()
    logger.info("Finished rating recalculation for %s matches", len(matches))


def main() -> None:
    parser = argparse.ArgumentParser(description="Tennis Udine maintenance CLI")
    subparsers = parser.add_subparsers(dest="command")

    recalc_parser = subparsers.add_parser("recalc-ratings", help="Recompute ratings for all matches")
    recalc_parser.add_argument("--algorithm", choices=["elo", "glicko2"], help="Override rating algorithm")

    args = parser.parse_args()
    if args.command == "recalc-ratings":
        recalc_ratings(args.algorithm)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
