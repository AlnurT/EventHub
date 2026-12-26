import pytest

from app.auth.exceptions import EmailAlreadyExistsError, InvalidCredentialsError
from app.auth.hashing import verify_password
from app.auth.schema import UserCreate, UserLogin
from app.auth.service import AuthService
from app.auth.tokens import jwt_decode
from app.models.user import Role


async def test_user_register(
    auth_service: AuthService, register_data: UserCreate
) -> None:
    user = await auth_service.register(register_data)

    assert user.id is not None
    assert user.name == register_data.name
    assert user.email == register_data.email
    assert user.role == Role.user
    assert user.created_at is not None
    assert user.hashed_password != register_data.password
    assert await verify_password(register_data.password, user.hashed_password)


async def test_user_register_duplicate_email(
    auth_service: AuthService, register_data: UserCreate
) -> None:
    await auth_service.register(register_data)

    with pytest.raises(EmailAlreadyExistsError):
        await auth_service.register(register_data)


async def test_user_login_email_is_case_insensitive(
    auth_service: AuthService,
) -> None:
    register_data = UserCreate(
        name="user",
        email="User@Example.com",
        password="Passw0rd!",
    )
    user = await auth_service.register(register_data)
    login_data = UserLogin(
        email="user@example.com",
        password=register_data.password,
    )
    token = await auth_service.login(login_data)

    assert user.email == login_data.email
    assert jwt_decode(token).sub == user.id


async def test_user_login(
    auth_service: AuthService, register_data: UserCreate
) -> None:
    user = await auth_service.register(register_data)
    login_data = UserLogin(
        email=register_data.email,
        password=register_data.password,
    )
    token = await auth_service.login(login_data)

    assert jwt_decode(token).sub == user.id


async def test_user_login_wrong_email(
    auth_service: AuthService, register_data: UserCreate
) -> None:
    await auth_service.register(register_data)
    login_data = UserLogin(
        email="wrong@example.com",
        password=register_data.password,
    )

    with pytest.raises(InvalidCredentialsError):
        await auth_service.login(login_data)


async def test_user_login_wrong_password(
    auth_service: AuthService, register_data: UserCreate
) -> None:
    await auth_service.register(register_data)
    login_data = UserLogin(
        email=register_data.email,
        password="Wr0ngPassw0rd!",
    )

    with pytest.raises(InvalidCredentialsError):
        await auth_service.login(login_data)


async def test_user_login_unknown_hash(
    auth_service: AuthService,
    register_data: UserCreate,
) -> None:
    broken_hash = "not-a-valid-hash"
    await auth_service.repo.create(
        name=register_data.name,
        email=register_data.email,
        hashed_password=broken_hash,
    )
    login_data = UserLogin(
        email=register_data.email,
        password=register_data.password,
    )

    with pytest.raises(InvalidCredentialsError):
        await auth_service.login(login_data)
