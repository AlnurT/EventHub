import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.exceptions import EmailAlreadyExistsError
from app.auth.repository import UserRepository
from app.auth.schema import UserCreate
from app.models.user import Role


async def test_user_create(session: AsyncSession) -> None:
    user = UserCreate(
        name="username",
        email="email",
        hashed_password="password",
        role=Role.user,
    )
    result = await UserRepository(session).create(user)

    assert result.id is not None
    assert result.name == user.name
    assert result.email == user.email
    assert result.role == user.role
    assert result.created_at is not None
    assert "hashed_password" not in result


async def test_user_email_duplicate(session: AsyncSession, user) -> None:
    user2 = UserCreate(
        name="username",
        email=user.email,
        hashed_password="password",
        role=Role.user,
    )

    with pytest.raises(EmailAlreadyExistsError) as exc_info:
        await UserRepository(session).create(user2)

    assert "Email duplicate" in str(exc_info.value)
