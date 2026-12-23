from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints

from users.schemas import Password, UserResponse


class InstallerRegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: Password
    company_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class InstallerRegisterResponse(BaseModel):
    user: UserResponse
