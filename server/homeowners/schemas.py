from pydantic import BaseModel, ConfigDict, EmailStr

from users.schemas import Password, UserResponse


class HomeownerRegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: Password


class HomeownerRegisterResponse(BaseModel):
    user: UserResponse
