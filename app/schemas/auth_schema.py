from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=50
    )
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128
    )


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128
    )


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"]


class TokenData(BaseModel):
    email: EmailStr | None = None


class APIKeyResponse(BaseModel):
    api_key: str
    token_type: Literal["api_key"] = "api_key"


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True
    )
