from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from .models import User

# The upper limit keeps huge inputs away from the password hasher.
Password = Annotated[str, Field(min_length=8, max_length=128)]


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: User.Role
