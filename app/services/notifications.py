"""Notification service stubs for future integrations."""

from __future__ import annotations

from typing import Iterable

from .. import models, schemas


def notify_match_suggestion(user: models.User, candidates: Iterable[schemas.MatchmakingCandidate]) -> None:
    """Placeholder notification logic.

    In production, this could push to email, push notifications, or an async queue.
    """

    # Respect user preferences; no notification if not opted-in.
    if not candidates or user.profile is None or not user.profile.notify_matchmaking:
        return
    # Example: print or send to structured log.
    # print(f"Match suggestions for user {user.id}: {[c.user_id for c in candidates]}")
    return None
