from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from installers.schemas import InstallerSummaryResponse
from projects.schemas import ProjectSummaryResponse

from .quote_sorts import QuoteSort
from .quote_statuses import QuoteStatus


class QuoteDetails(BaseModel):
    """The fields an installer fills in, shared by create and update."""

    model_config = ConfigDict(extra="forbid")

    system_size_kw: Decimal = Field(gt=0, max_digits=5, decimal_places=2)
    total_price_usd: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    panel_manufacturer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    panel_count: int = Field(gt=0, le=10_000)
    warranty_years: int = Field(ge=0, le=100)
    estimated_annual_production_kwh: int = Field(gt=0, le=10_000_000)
    message: Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)] = ""


class QuoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    status: QuoteStatus
    system_size_kw: Decimal
    total_price_usd: Decimal
    price_per_watt_usd: Decimal
    panel_manufacturer: str
    panel_count: int
    warranty_years: int
    estimated_annual_production_kwh: int
    message: str
    created_at: datetime
    updated_at: datetime


class QuoteWithProjectResponse(QuoteResponse):
    project: ProjectSummaryResponse


class QuoteWithInstallerResponse(QuoteResponse):
    installer: InstallerSummaryResponse


class QuoteCreateRequest(QuoteDetails):
    project_id: int


class QuoteCreateResponse(BaseModel):
    quote: QuoteResponse


class QuoteUpdateRequest(QuoteDetails):
    quote_id: int


class QuoteUpdateResponse(BaseModel):
    quote: QuoteResponse


class QuoteWithdrawRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quote_id: int


class QuoteWithdrawResponse(BaseModel):
    quote: QuoteResponse


class QuoteMineRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class QuoteMineResponse(BaseModel):
    quotes: list[QuoteWithProjectResponse]


class QuoteListRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: int
    sort: QuoteSort = QuoteSort.TOTAL_PRICE


class QuoteListResponse(BaseModel):
    quotes: list[QuoteWithInstallerResponse]


class QuoteAcceptRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quote_id: int


class QuoteAcceptResponse(BaseModel):
    quote: QuoteResponse
