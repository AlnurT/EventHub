from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.exceptions import EmailAlreadyExistsError
from app.models import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self, *, email: str, name: str, hashed_password: str
    ) -> User:
        try:
            user = User(
                email=email,
                name=name,
                hashed_password=hashed_password,
            )
            async with self.session.begin_nested():
                self.session.add(user)
                await self.session.flush()

        except IntegrityError as exc:
            if "uq_users_email" in str(exc.orig):
                raise EmailAlreadyExistsError("Email duplicate") from exc
            raise

        return user

    async def get_by_id(self, user_id: UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        get_stmt = select(User).where(User.email == email)
        user = await self.session.scalars(get_stmt)
        return user.one_or_none()
