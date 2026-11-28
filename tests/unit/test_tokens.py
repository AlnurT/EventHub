from datetime import timedelta

import jwt
import pytest

from app.auth.exceptions import TokenDecodeError
from app.auth.tokens import jwt_decode, jwt_encode
from app.core.config import settings


def test_decode(user_id):
    token = jwt_encode(user_id)
    decoded = jwt_decode(token)

    assert decoded.sub == user_id
    assert decoded.exp - decoded.iat == timedelta(
        minutes=settings.JWT_EXPIRATION_MINUTES
    )


def test_encode_custom_delta(user_id):
    token = jwt_encode(user_id, expires_delta=timedelta(hours=1))
    decoded = jwt_decode(token)

    assert decoded.exp - decoded.iat == timedelta(hours=1)


def test_encode_zero_delta_is_not_replaced_by_default(user_id):
    token = jwt_encode(user_id, expires_delta=timedelta(0))
    payload = jwt.decode(
        token,
        key=settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        options={"verify_exp": False},
    )
    assert payload["exp"] == payload["iat"]


def test_decode_expired_token(user_id):
    token = jwt_encode(user_id, expires_delta=timedelta(seconds=-1))

    with pytest.raises(TokenDecodeError):
        jwt_decode(token)


def test_decode_forged_signature(user_id):
    token = jwt_encode(user_id)
    header, payload, signature = token.split(".")
    bad_char = "a" if signature[0] != "a" else "b"
    forged_token = f"{header}.{payload}.{bad_char}{signature[1:]}"

    with pytest.raises(TokenDecodeError):
        jwt_decode(forged_token)


def test_decode_wrong_token():
    with pytest.raises(TokenDecodeError):
        jwt_decode("not.a.token")


@pytest.mark.parametrize(
    "claim",
    ["sub", "iat", "exp"],
)
def test_decode_wrong_require(user_id, claim, make_token):
    token = make_token(user_id, drop=claim)

    with pytest.raises(TokenDecodeError):
        jwt_decode(token)


def test_decode_wrong_sub(make_token):
    token = make_token("abc")

    with pytest.raises(TokenDecodeError):
        jwt_decode(token)


@pytest.mark.parametrize(
    ("algorithm", "key"),
    [
        ("HS512", settings.JWT_SECRET_KEY),
        ("none", ""),
    ],
    ids=["hs512", "none"],
)
def test_decode_rejects_other_algorithm(user_id, algorithm, key, make_token):
    token = make_token(user_id, key=key, algorithm=algorithm)

    with pytest.raises(TokenDecodeError):
        jwt_decode(token)
