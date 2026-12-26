import logging

from pwdlib.exceptions import UnknownHashError

from app.auth.exceptions import InvalidCredentialsError
from app.auth.hashing import hash_password, verify_password
from app.auth.repository import UserRepository
from app.auth.schema import UserCreate, UserLogin
from app.auth.tokens import jwt_encode
from app.models import User

logger = logging.getLogger(__name__)
_DUMMY_PASSWORD = "dummy-password-for-timing-only"
_dummy_hash: str | None = None


async def _get_dummy_hash() -> str:
    global _dummy_hash
    if _dummy_hash is None:
        _dummy_hash = await hash_password(_DUMMY_PASSWORD)
    return _dummy_hash


class AuthService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    async def register(self, data: UserCreate) -> User:
        hashed_password = await hash_password(data.password)

        return await self.repo.create(
            name=data.name,
            email=data.email,
            hashed_password=hashed_password,
        )

    async def login(self, data: UserLogin) -> str:
        user = await self.repo.get_by_email(data.email)
        hashed_password = (
            user.hashed_password if user else await _get_dummy_hash()
        )

        try:
            is_password_correct = await verify_password(
                data.password, hashed_password
            )
        except UnknownHashError:
            logger.error(
                "Unknown password hash format for user_id=%s",
                user.id if user else None,
            )
            raise InvalidCredentialsError from None

        if user is None or not is_password_correct:
            raise InvalidCredentialsError

        return jwt_encode(user.id)
