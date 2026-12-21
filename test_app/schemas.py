from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ErrorResponse(BaseModel):
    errors: list[dict[str, Any]]


class CsrfRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CsrfResponse(BaseModel):
    pass


class ItemListRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ItemSearchRequest(BaseModel):
    q: str = Field(min_length=1)


class ItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ItemListResponse(BaseModel):
    items: list[ItemResponse]
