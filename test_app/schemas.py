from typing import Any

from pydantic import BaseModel, ConfigDict


class ErrorResponse(BaseModel):
    errors: list[dict[str, Any]]


class CsrfRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CsrfResponse(BaseModel):
    pass


class ItemListRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    q: str = ""


class ItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ItemListResponse(BaseModel):
    items: list[ItemResponse]
