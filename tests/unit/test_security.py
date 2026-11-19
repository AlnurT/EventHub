import pytest
from pwdlib.exceptions import UnknownHashError

from app.core.security import hash_password, verify_password


async def test_hash_password(password):
    hash_pass = await hash_password(password)
    assert password != hash_pass
    assert hash_pass.startswith("$argon2")


async def test_verify_password(password, hash_pass):
    assert await verify_password(password, hash_pass)


async def test_verify_password_for_another_password(hash_pass):
    assert not await verify_password("wrong", hash_pass)


async def test_verify_password_for_wrong_hash(password):
    with pytest.raises(UnknownHashError):
        await verify_password(password, "not_hash")


async def test_hash_password_is_salted(password):
    hash_pass1 = await hash_password(password)
    hash_pass2 = await hash_password(password)
    assert hash_pass1 != hash_pass2
