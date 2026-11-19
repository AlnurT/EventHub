import pytest

from app.core.security import hash_password


@pytest.fixture(scope="session")
def password():
    return "pass"


@pytest.fixture(scope="session")
async def hash_pass(password):
    return await hash_password(password)
