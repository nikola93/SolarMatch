from pydantic import BaseModel, ConfigDict


class ItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ItemListResponse(BaseModel):
    items: list[ItemResponse]
