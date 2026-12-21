from typing import Any

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    errors: list[dict[str, Any]]
