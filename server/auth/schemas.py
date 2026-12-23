from pydantic import BaseModel, ConfigDict, EmailStr, Field

from users.schemas import UserResponse


class CsrfRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CsrfResponse(BaseModel):
    pass


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(max_length=128)


class LoginResponse(BaseModel):
    user: UserResponse


class LogoutRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LogoutResponse(BaseModel):
    pass


class MeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MeResponse(BaseModel):
    user: UserResponse
