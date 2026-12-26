from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from app.models.user import Role

NameStr = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]
LowerEmail = Annotated[
    EmailStr,
    StringConstraints(to_lower=True, strip_whitespace=True),
]
PasswordStr = Annotated[
    str,
    StringConstraints(min_length=8, max_length=128),
]


class UserBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: NameStr
    email: LowerEmail


class UserLogin(BaseModel):
    email: LowerEmail
    password: str = Field(repr=False)


class UserCreate(UserBase):
    password: PasswordStr = Field(repr=False)


class UserRead(UserBase):
    id: UUID
    role: Role
    created_at: datetime


class TokenPayload(BaseModel):
    sub: UUID
    iat: datetime
    exp: datetime
