from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.exceptions import EmailAlreadyExistsError
from app.auth.schema import UserCreate, UserRead
from app.models import User


class UserRepository:
    model = User

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, user: UserCreate) -> UserRead:
        try:
            create_stmt = (
                insert(self.model)
                .values(**user.model_dump())
                .returning(self.model)
            )
            result = await self.session.execute(create_stmt)
            res = result.scalar_one()
            return UserRead.model_validate(res, from_attributes=True)
        except IntegrityError as exc:
            raise EmailAlreadyExistsError("Email duplicate") from exc

    async def get_user_by_id(self, email: str):
        pass

    async def get_user_by_email(self, email: str):
        pass
