from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from .project_statuses import ProjectStatus
from .roof_types import RoofType
from .state_codes import StateCode


class HomeownerProjectCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    street_address: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    zip_code: Annotated[str, StringConstraints(pattern=r"^[0-9]{5}$")]
    state: StateCode
    average_monthly_bill_usd: int = Field(gt=0, le=100_000)
    roof_type: RoofType
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)] = ""


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: ProjectStatus
    street_address: str
    zip_code: str
    state: StateCode
    average_monthly_bill_usd: int
    roof_type: RoofType
    note: str
    created_at: datetime


class HomeownerProjectCreateResponse(BaseModel):
    project: ProjectResponse


class HomeownerProjectListRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class HomeownerProjectListResponse(BaseModel):
    projects: list[ProjectResponse]


class HomeownerProjectGetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: int


class HomeownerProjectGetResponse(BaseModel):
    project: ProjectResponse


class InstallerProjectListRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    state: StateCode | None = None


class ProjectSummaryResponse(BaseModel):
    """What an installer sees while browsing. The street address is left out on purpose."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    zip_code: str
    state: StateCode
    average_monthly_bill_usd: int
    roof_type: RoofType
    note: str
    created_at: datetime


class InstallerProjectListResponse(BaseModel):
    projects: list[ProjectSummaryResponse]


class InstallerProjectGetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: int


class InstallerProjectGetResponse(BaseModel):
    project: ProjectSummaryResponse
