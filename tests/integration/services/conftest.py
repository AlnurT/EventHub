import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.repository import UserRepository
from app.auth.schema import UserCreate
from app.auth.service import AuthService


@pytest.fixture
def auth_service(session: AsyncSession) -> AuthService:
    return AuthService(UserRepository(session))


@pytest.fixture
def register_data() -> UserCreate:
    return UserCreate(
        name="user",
        email="user@example.com",
        password="Passw0rd!",
    )
