from pydantic import BaseModel


class ErrorDetail(BaseModel):
    """One entry in the shape of Pydantic's validation errors; loc is ["body", "data", <field>]."""

    type: str
    loc: list[str | int]
    msg: str


class ErrorResponse(BaseModel):
    errors: list[ErrorDetail]
