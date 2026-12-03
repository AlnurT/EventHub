from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.user import Role


class UserBase(BaseModel):
    name: str = Field(max_length=255)
    email: str = Field(max_length=255)
    role: Role


class UserCreate(UserBase):
    hashed_password: str


class UserRead(UserBase):
    id: UUID
    created_at: datetime


class TokenPayload(BaseModel):
    sub: UUID
    iat: datetime
    exp: datetime
