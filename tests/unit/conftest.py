from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
import pytest
from uuid6 import uuid7

from app.auth.hashing import hash_password
from app.core.config import settings


@pytest.fixture(scope="session")
def password():
    return "pass"


@pytest.fixture(scope="session")
async def hash_pass(password):
    return await hash_password(password)


@pytest.fixture(scope="session")
def user_id():
    return uuid7()


@pytest.fixture(scope="session")
def make_token():
    def _make_token(
        sub: UUID | str,
        *,
        drop: str | None = None,
        key: str | None = None,
        algorithm: str | None = None,
        delta: timedelta | None = None,
    ):
        now = datetime.now(UTC)
        if delta is None:
            delta = timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)

        payload = {
            "sub": str(sub),
            "iat": now,
            "exp": now + delta,
        }
        if drop is not None:
            payload.pop(drop)

        return jwt.encode(
            payload,
            key=settings.JWT_SECRET_KEY if key is None else key,
            algorithm=settings.JWT_ALGORITHM
            if algorithm is None
            else algorithm,
        )

    return _make_token
