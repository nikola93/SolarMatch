from pydantic import BaseModel, EmailStr, Field

from config.schemas import RequestSchema
from users.schemas import UserResponse


class CsrfRequest(RequestSchema):
    pass


class CsrfResponse(BaseModel):
    pass


class LoginRequest(RequestSchema):
    email: EmailStr
    password: str = Field(max_length=128)


class LoginResponse(BaseModel):
    user: UserResponse


class LogoutRequest(RequestSchema):
    pass


class LogoutResponse(BaseModel):
    pass


class MeRequest(RequestSchema):
    pass


class MeResponse(BaseModel):
    user: UserResponse
