from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.refresh_token import RefreshToken
from app.models.user import User


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def create_user(db: Session, email: str, password: str) -> User:
    existing_user = get_user_by_email(db, email)
    if existing_user:
        raise ValueError("Email is already registered")

    user = User(email=email, hashed_password=hash_password(password), is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User:
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        raise ValueError("Invalid email or password")
    if not user.is_active:
        raise ValueError("User account is inactive")
    return user


def issue_tokens(db: Session, user: User) -> tuple[str, str]:
    access_token = create_access_token(str(user.id))
    refresh_token, expires_at = create_refresh_token(str(user.id))

    refresh_token_row = RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=expires_at,
        is_revoked=False,
    )
    db.add(refresh_token_row)
    db.commit()

    return access_token, refresh_token


def validate_access_token(token: str) -> dict:
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise ValueError("Token is not an access token")
    return payload


def rotate_refresh_token(db: Session, refresh_token: str) -> tuple[str, str]:
    payload = decode_token(refresh_token)
    if payload.get("type") != "refresh":
        raise ValueError("Token is not a refresh token")

    stored_token = db.scalar(select(RefreshToken).where(RefreshToken.token == refresh_token))
    if not stored_token:
        raise ValueError("Refresh token not found")
    if stored_token.is_revoked:
        raise ValueError("Refresh token has been revoked")
    if stored_token.expires_at < datetime.now(timezone.utc):
        raise ValueError("Refresh token has expired")

    stored_token.is_revoked = True

    user = db.get(User, stored_token.user_id)
    if not user or not user.is_active:
        raise ValueError("User is invalid or inactive")

    new_access_token = create_access_token(str(user.id))
    new_refresh_token, expires_at = create_refresh_token(str(user.id))

    db.add(
        RefreshToken(
            user_id=user.id,
            token=new_refresh_token,
            expires_at=expires_at,
            is_revoked=False,
        )
    )
    db.commit()
    return new_access_token, new_refresh_token


def revoke_refresh_token(db: Session, refresh_token: str) -> None:
    stored_token = db.scalar(select(RefreshToken).where(RefreshToken.token == refresh_token))
    if not stored_token:
        raise ValueError("Refresh token not found")
    stored_token.is_revoked = True
    db.commit()
