from pydantic import BaseModel, EmailStr

from config.schemas import RequestSchema
from users.schemas import Password, UserResponse


class HomeownerRegisterRequest(RequestSchema):
    email: EmailStr
    password: Password


class HomeownerRegisterResponse(BaseModel):
    user: UserResponse
