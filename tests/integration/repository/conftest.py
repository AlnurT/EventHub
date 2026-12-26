import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.repository import UserRepository


@pytest.fixture
def user_repo(session: AsyncSession) -> UserRepository:
    return UserRepository(session)
