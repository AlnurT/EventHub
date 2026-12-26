import pytest
from pydantic import ValidationError

from app.auth.schema import UserBase, UserCreate, UserLogin

EMAIL = "user@example.com"
NAME = "user"


# --- name ---


def test_name_is_stripped() -> None:
    name = "  User  "
    user = UserBase(
        name=name,
        email=EMAIL,
    )
    assert user.name == name.strip()


def test_name_keeps_case() -> None:
    user = UserBase(name="User", email=EMAIL)
    assert user.name == "User"


@pytest.mark.parametrize("name", ["a", "a" * 255])
def test_name_valid_length(name: str) -> None:
    user = UserBase(
        name=name,
        email=EMAIL,
    )
    assert user.name == name


@pytest.mark.parametrize(
    "name",
    ["", "  ", "a" * 256],
)
def test_name_invalid_length(name: str) -> None:
    with pytest.raises(ValidationError):
        UserBase(
            name=name,
            email=EMAIL,
        )


# --- email ---


def test_email_is_normalized() -> None:
    email = "  User@Example.com  "
    user = UserBase(
        name=NAME,
        email=email,
    )
    assert user.email == "user@example.com"


def test_email_too_long() -> None:
    with pytest.raises(ValidationError):
        UserBase(name=NAME, email="a" * 256 + "@example.com")


# --- password ---


@pytest.mark.parametrize("length", [8, 128])
def test_password_valid_length(length: int) -> None:
    password = "1" * length
    user = UserCreate(
        name=NAME,
        email=EMAIL,
        password=password,
    )
    assert user.password == password


@pytest.mark.parametrize("length", [0, 7, 129])
def test_password_invalid_length(length: int) -> None:
    password = "1" * length
    with pytest.raises(ValidationError):
        UserCreate(
            name=NAME,
            email=EMAIL,
            password=password,
        )


def test_password_not_in_repr() -> None:
    password = "S3cretValue!"
    user = UserCreate(
        name=NAME,
        email=EMAIL,
        password=password,
    )
    assert password not in repr(user)
    assert password not in str(user)


# --- role ---


def test_role_is_not_accepted() -> None:
    user = UserCreate.model_validate(
        {
            "name": NAME,
            "email": EMAIL,
            "password": "1" * 8,
            "role": "admin",
        }
    )
    assert not hasattr(user, "role")


# --- login ---


def test_login_email_is_normalized() -> None:
    email = "  User@Example.com  "
    user = UserLogin(
        email=email,
        password="1" * 8,
    )
    assert user.email == "user@example.com"


def test_login_email_too_long() -> None:
    with pytest.raises(ValidationError):
        UserLogin(
            email="a" * 256 + "@example.com",
            password="1" * 8,
        )


@pytest.mark.parametrize("length", [1, 8, 128, 129])
def test_login_password_no_length_limit(length: int) -> None:
    password = "1" * length
    user = UserLogin(
        email=EMAIL,
        password=password,
    )
    assert user.password == password


def test_login_password_not_in_repr() -> None:
    password = "S3cretValue!"
    user = UserLogin(email=EMAIL, password=password)

    assert password not in repr(user)
    assert password not in str(user)
