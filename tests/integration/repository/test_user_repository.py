import pytest
from sqlalchemy.exc import IntegrityError
from uuid6 import uuid7

from app.auth.exceptions import EmailAlreadyExistsError
from app.auth.repository import UserRepository
from app.models.user import Role, User


async def test_user_create(user_repo: UserRepository) -> None:
    user = await user_repo.create(
        email="user@example.com",
        name="user",
        hashed_password="12345",
    )

    assert user.id is not None
    assert user.name == "user"
    assert user.email == "user@example.com"
    assert user.role == Role.user
    assert user.created_at is not None
    assert user.hashed_password == "12345"


async def test_user_name_error(user_repo: UserRepository) -> None:
    with pytest.raises(IntegrityError):
        await user_repo.create(
            email="user@example.com",
            name=None,
            hashed_password="12345",
        )


async def test_user_email_duplicate(
    user_repo: UserRepository, user: User
) -> None:
    with pytest.raises(EmailAlreadyExistsError) as exc_info:
        await user_repo.create(
            email=user.email,
            name="user2",
            hashed_password="12345",
        )

    assert "Email duplicate" in str(exc_info.value)


async def test_user_get_by_id(user_repo: UserRepository, user: User) -> None:
    result = await user_repo.get_by_id(user.id)

    assert result is not None
    assert result.id == user.id
    assert result.email == user.email


async def test_user_get_by_wrong_id(
    user_repo: UserRepository, user: User
) -> None:
    wrong_id = uuid7()
    result = await user_repo.get_by_id(wrong_id)

    assert result is None


async def test_user_get_by_email(user_repo: UserRepository, user: User) -> None:
    result = await user_repo.get_by_email(user.email)

    assert result is not None
    assert result.id == user.id
    assert result.email == user.email


async def test_user_get_by_wrong_email(
    user_repo: UserRepository, user: User
) -> None:
    wrong_email = "abc"
    result = await user_repo.get_by_email(wrong_email)

    assert result is None


async def test_session_usable_after_duplicate(
    user_repo: UserRepository, user: User
) -> None:
    with pytest.raises(EmailAlreadyExistsError):
        await user_repo.create(
            email=user.email,
            name="duplicate",
            hashed_password="12345",
        )

    created = await user_repo.create(
        email="other@example.com",
        name="other",
        hashed_password="12345",
    )
    assert await user_repo.get_by_email(created.email) is created
