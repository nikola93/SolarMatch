from pydantic import BaseModel, ConfigDict


class CsrfRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CsrfResponse(BaseModel):
    pass
