from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from pydantic import ValidationError

from app.auth.exceptions import TokenDecodeError
from app.auth.schema import TokenPayload
from app.core.config import settings


def jwt_encode(user_id: UUID, expires_delta: timedelta | None = None) -> str:
    now = datetime.now(UTC)
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + expires_delta,
    }

    return jwt.encode(
        payload, key=settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )


def jwt_decode(encoded: str) -> TokenPayload:
    try:
        decoded = jwt.decode(
            encoded,
            key=settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["exp", "iat", "sub"]},
        )
        return TokenPayload.model_validate(decoded)
    except (jwt.PyJWTError, ValidationError) as exc:
        raise TokenDecodeError from exc
