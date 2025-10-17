"""Authentication routes."""

import re
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from ..config import get_settings
from ..dependencies import get_db
from .. import models, schemas
from ..rate_limiter import auth_limiter, refresh_limiter

router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def validate_password_strength(password: str) -> None:
    """Ensure password meets minimal complexity requirements."""
    if len(password) < 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must be at least 8 characters")
    if not re.search(r"[A-Z]", password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must include an uppercase letter")
    if not re.search(r"[a-z]", password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must include a lowercase letter")
    if not re.search(r"\d", password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must include a number")


def create_token(
    subject: int,
    expires_delta: timedelta,
    secret: str,
    algorithm: str,
    token_type: str,
) -> str:
    expire = datetime.utcnow() + expires_delta
    payload = {"sub": str(subject), "exp": expire, "type": token_type}
    return jwt.encode(payload, secret, algorithm=algorithm)


@router.post("/register", response_model=schemas.UserDetail)
def register_user(
    payload: schemas.UserCreate,
    db: Session = Depends(get_db),
    _: None = Depends(auth_limiter.dependency("auth:register")),
) -> schemas.UserDetail:
    """Register a new user."""
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    validate_password_strength(payload.password)

    settings = get_settings()
    algorithm = models.RatingAlgorithm(settings.rating_algorithm)

    user = models.User(email=payload.email, hashed_password=get_password_hash(payload.password))
    db.add(user)
    db.flush()

    profile = models.Profile(
        user_id=user.id,
        first_name=payload.first_name,
        last_name=payload.last_name,
        city=payload.city,
        playing_hand=payload.playing_hand,
        preferred_surfaces=payload.preferred_surfaces,
        available_time_slots=payload.available_time_slots,
        notify_matchmaking=payload.notify_matchmaking,
    )
    user.profile = profile
    db.add(profile)

    rating_kwargs: dict[str, float | models.RatingAlgorithm] = {}
    if algorithm == models.RatingAlgorithm.glicko2:
        rating_kwargs["rating_deviation"] = settings.glicko_default_rating_deviation
        rating_kwargs["volatility"] = settings.glicko_default_volatility

    rating = models.Rating(
        user_id=user.id,
        current_rating=payload.initial_rating,
        algorithm=algorithm,
        **rating_kwargs,
    )
    user.rating = rating
    db.add(rating)

    db.commit()
    db.refresh(user)
    return user


@router.post("/token", response_model=schemas.Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
    _: None = Depends(auth_limiter.dependency("auth:token")),
) -> schemas.Token:
    """Authenticate a user and return access token."""
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    settings = get_settings()
    access_token = create_token(
        subject=user.id,
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        secret=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        token_type="access",
    )
    refresh_token = create_token(
        subject=user.id,
        expires_delta=timedelta(minutes=settings.refresh_token_expire_minutes),
        secret=settings.jwt_refresh_secret_key,
        algorithm=settings.jwt_algorithm,
        token_type="refresh",
    )
    return schemas.Token(access_token=access_token, refresh_token=refresh_token, token_type="bearer")


@router.post("/refresh", response_model=schemas.Token)
def refresh_access_token(
    payload: schemas.RefreshTokenRequest, _: None = Depends(refresh_limiter.dependency("auth:refresh"))
) -> schemas.Token:
    """Exchange refresh token for new access token."""
    settings = get_settings()
    try:
        decoded = jwt.decode(
            payload.refresh_token,
            settings.jwt_refresh_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        if decoded.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token type")
        subject = decoded.get("sub")
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc

    if subject is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    try:
        user_id = int(subject)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc

    access_token = create_token(
        subject=user_id,
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        secret=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        token_type="access",
    )
    return schemas.Token(access_token=access_token, token_type="bearer")


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_user() -> None:
    """Stateless logout endpoint for clients to clear tokens."""
    return None
