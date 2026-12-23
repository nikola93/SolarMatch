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


class InstallerSummaryResponse(BaseModel):
    """What a homeowner sees of the installer behind a quote."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    company_name: str
