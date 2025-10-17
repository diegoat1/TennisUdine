"""API router aggregator."""

from fastapi import APIRouter

from . import auth, users, matches, leaderboard, matchmaking, questionnaire

router = APIRouter(prefix="/api")
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(matches.router, prefix="/matches", tags=["matches"])
router.include_router(leaderboard.router, prefix="/leaderboard", tags=["leaderboard"])
router.include_router(matchmaking.router, prefix="/matchmaking", tags=["matchmaking"])
router.include_router(questionnaire.router, prefix="/questionnaire", tags=["questionnaire"])

