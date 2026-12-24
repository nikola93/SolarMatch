from pydantic import BaseModel, ConfigDict, field_validator
from pydantic_core import PydanticCustomError


class RequestSchema(BaseModel):
    """The base of every request schema: unknown fields and NUL characters are refused."""

    model_config = ConfigDict(extra="forbid")

    @field_validator("*", mode="before")
    @classmethod
    def reject_nul(cls, value: object) -> object:
        # Postgres cannot store a NUL character in text, so it would otherwise end as a 500.
        if isinstance(value, str) and "\x00" in value:
            raise PydanticCustomError("nul_character", "Remove the character that cannot be stored.")
        return value


class ErrorDetail(BaseModel):
    """One entry in the shape of Pydantic's validation errors; loc is ["body", "data", <field>]."""

    type: str
    loc: list[str | int]
    msg: str


class ErrorResponse(BaseModel):
    errors: list[ErrorDetail]
