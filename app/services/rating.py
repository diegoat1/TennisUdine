"""Rating calculation strategies (ELO and Glicko-2)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable

from sqlalchemy.orm import Session

from .. import models
from ..config import get_settings

GLICKO_SCALE = 173.7178


@dataclass
class RatingUpdate:
    user_id: int
    old_rating: int
    new_rating: int
    rating_delta: int
    algorithm: models.RatingAlgorithm
    k_factor: int | None = None
    old_rating_deviation: float | None = None
    new_rating_deviation: float | None = None
    old_volatility: float | None = None
    new_volatility: float | None = None


class RatingStrategy:
    """Base strategy interface."""

    algorithm: models.RatingAlgorithm

    def update(self, db: Session, match: models.Match, winner_id: int) -> Iterable[RatingUpdate]:
        raise NotImplementedError


def ensure_rating(
    db: Session, participant: models.MatchParticipant, algorithm: models.RatingAlgorithm
) -> models.Rating:
    """Ensure a participant has a rating record aligned with the strategy."""
    settings = get_settings()
    rating = participant.user.rating
    if rating is None:
        rating = models.Rating(
            user_id=participant.user_id,
            current_rating=settings.initial_rating_default,
            rating_deviation=(
                settings.glicko_default_rating_deviation if algorithm == models.RatingAlgorithm.glicko2 else None
            ),
            volatility=(
                settings.glicko_default_volatility if algorithm == models.RatingAlgorithm.glicko2 else None
            ),
            algorithm=algorithm,
        )
        db.add(rating)
        db.flush()
        participant.user.rating = rating
    else:
        rating.algorithm = algorithm
        if algorithm == models.RatingAlgorithm.glicko2:
            if rating.rating_deviation is None:
                rating.rating_deviation = settings.glicko_default_rating_deviation
            if rating.volatility is None:
                rating.volatility = settings.glicko_default_volatility
    return rating


class EloRatingStrategy(RatingStrategy):
    """Classic ELO implementation with adaptive K factor."""

    algorithm = models.RatingAlgorithm.elo

    @staticmethod
    def expected_score(player_rating: int, opponent_rating: int) -> float:
        exponent = (opponent_rating - player_rating) / 400
        return 1 / (1 + math.pow(10, exponent))

    @staticmethod
    def determine_k_factor(rating: int, matches_played: int) -> int:
        if matches_played < 15:
            return 40
        if rating < 1800:
            return 24
        if rating < 2100:
            return 20
        return 16

    def update(self, db: Session, match: models.Match, winner_id: int) -> Iterable[RatingUpdate]:
        participants = match.participants
        if len(participants) != 2:
            raise ValueError("ELO update currently supports singles matches only.")

        updates: list[RatingUpdate] = []
        settings = get_settings()

        for participant in participants:
            rating = ensure_rating(db, participant, self.algorithm)

            history_count = (
                db.query(models.RatingHistory)
                .filter(models.RatingHistory.user_id == participant.user_id)
                .count()
            )

            opponent_participant = next(p for p in participants if p.user_id != participant.user_id)
            opponent_rating = (
                opponent_participant.user.rating.current_rating
                if opponent_participant.user.rating
                else settings.initial_rating_default
            )

            old_rating = rating.current_rating
            old_rd = rating.rating_deviation
            old_vol = rating.volatility

            k_factor = self.determine_k_factor(old_rating, history_count)
            expected = self.expected_score(old_rating, opponent_rating)
            score = 1.0 if participant.user_id == winner_id else 0.0

            new_rating = old_rating + round(k_factor * (score - expected))
            rating.current_rating = new_rating
            rating.k_factor = k_factor

            history = models.RatingHistory(
                rating_id=rating.id,
                user_id=participant.user_id,
                match_id=match.id,
                old_rating=old_rating,
                new_rating=new_rating,
                rating_delta=new_rating - old_rating,
                k_factor=k_factor,
                algorithm=self.algorithm,
                old_rating_deviation=old_rd,
                new_rating_deviation=rating.rating_deviation,
                old_volatility=old_vol,
                new_volatility=rating.volatility,
            )
            db.add(history)

            updates.append(
                RatingUpdate(
                    user_id=participant.user_id,
                    old_rating=old_rating,
                    new_rating=new_rating,
                    rating_delta=new_rating - old_rating,
                    algorithm=self.algorithm,
                    k_factor=k_factor,
                    old_rating_deviation=old_rd,
                    new_rating_deviation=rating.rating_deviation,
                    old_volatility=old_vol,
                    new_volatility=rating.volatility,
                )
            )

        return updates


class Glicko2RatingStrategy(RatingStrategy):
    """Glicko-2 rating implementation for singles matches."""

    algorithm = models.RatingAlgorithm.glicko2

    def update(self, db: Session, match: models.Match, winner_id: int) -> Iterable[RatingUpdate]:
        participants = match.participants
        if len(participants) != 2:
            raise ValueError("Glicko-2 update currently supports singles matches only.")

        updates: list[RatingUpdate] = []
        settings = get_settings()
        tau = settings.glicko_tau
        min_rd = settings.glicko_min_rating_deviation

        for participant in participants:
            rating = ensure_rating(db, participant, self.algorithm)
            opponent_participant = next(p for p in participants if p.user_id != participant.user_id)
            opponent_rating = ensure_rating(db, opponent_participant, self.algorithm)

            old_rating = rating.current_rating
            old_rd = rating.rating_deviation or settings.glicko_default_rating_deviation
            old_vol = rating.volatility or settings.glicko_default_volatility

            mu = (old_rating - 1500) / GLICKO_SCALE
            phi = old_rd / GLICKO_SCALE
            sigma = old_vol

            opp_mu = (opponent_rating.current_rating - 1500) / GLICKO_SCALE
            opp_phi = (opponent_rating.rating_deviation or settings.glicko_default_rating_deviation) / GLICKO_SCALE

            g_phi = 1 / math.sqrt(1 + 3 * (opp_phi**2) / (math.pi**2))
            expected = 1 / (1 + math.exp(-g_phi * (mu - opp_mu)))
            score = 1.0 if participant.user_id == winner_id else 0.0

            v = 1 / (g_phi**2 * expected * (1 - expected))
            delta = v * g_phi * (score - expected)

            sigma_prime = self._update_volatility(phi, delta, v, sigma, tau)
            phi_star = math.sqrt(phi**2 + sigma_prime**2)
            phi_prime = 1 / math.sqrt((1 / phi_star**2) + (1 / v))

            mu_prime = mu + (phi_prime**2) * g_phi * (score - expected)

            new_rating = round(mu_prime * GLICKO_SCALE + 1500)
            new_rd = max(min(phi_prime * GLICKO_SCALE, settings.glicko_default_rating_deviation), min_rd)

            rating.current_rating = new_rating
            rating.rating_deviation = new_rd
            rating.volatility = sigma_prime
            rating.k_factor = None

            history = models.RatingHistory(
                rating_id=rating.id,
                user_id=participant.user_id,
                match_id=match.id,
                old_rating=old_rating,
                new_rating=new_rating,
                rating_delta=new_rating - old_rating,
                k_factor=None,
                algorithm=self.algorithm,
                old_rating_deviation=old_rd,
                new_rating_deviation=new_rd,
                old_volatility=old_vol,
                new_volatility=sigma_prime,
            )
            db.add(history)

            updates.append(
                RatingUpdate(
                    user_id=participant.user_id,
                    old_rating=old_rating,
                    new_rating=new_rating,
                    rating_delta=new_rating - old_rating,
                    algorithm=self.algorithm,
                    k_factor=None,
                    old_rating_deviation=old_rd,
                    new_rating_deviation=new_rd,
                    old_volatility=old_vol,
                    new_volatility=sigma_prime,
                )
            )

        return updates

    @staticmethod
    def _update_volatility(phi: float, delta: float, v: float, sigma: float, tau: float) -> float:
        """Glicko-2 volatility iteration."""
        epsilon = 1e-6
        a = math.log(sigma**2)

        def f(x: float) -> float:
            exp_x = math.exp(x)
            numerator = exp_x * (delta**2 - phi**2 - v - exp_x)
            denominator = 2 * (phi**2 + v + exp_x) ** 2
            return (numerator / denominator) - ((x - a) / (tau**2))

        A = a
        if delta**2 > phi**2 + v:
            B = math.log(delta**2 - phi**2 - v)
        else:
            k = 1
            while f(A - k * tau) < 0:
                k += 1
            B = A - k * tau

        fA = f(A)
        fB = f(B)

        while abs(B - A) > epsilon:
            C = A + (A - B) * fA / (fB - fA)
            fC = f(C)
            if fC * fB < 0:
                A = B
                fA = fB
            else:
                fA /= 2
            B = C
            fB = fC

        return math.exp(A / 2)


def get_rating_strategy(algorithm: models.RatingAlgorithm) -> RatingStrategy:
    """Return rating strategy for the given algorithm."""
    if algorithm == models.RatingAlgorithm.glicko2:
        return Glicko2RatingStrategy()
    return EloRatingStrategy()
