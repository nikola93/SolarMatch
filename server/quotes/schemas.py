from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from config.schemas import RequestSchema
from installers.schemas import InstallerSummaryResponse
from projects.schemas import ProjectSummaryResponse

from .constants.quote_sorts import QuoteSort
from .constants.quote_statuses import QuoteStatus


class QuoteDetails(RequestSchema):
    """The fields an installer fills in, shared by create and update."""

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
    version: int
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
    """An installer's own quote. The street address is null until the quote is accepted."""

    project: ProjectSummaryResponse
    project_street_address: str | None


class QuoteWithInstallerResponse(QuoteResponse):
    installer: InstallerSummaryResponse


class InstallerQuoteCreateRequest(QuoteDetails):
    project_id: int


class InstallerQuoteCreateResponse(BaseModel):
    quote: QuoteResponse


class InstallerQuoteUpdateRequest(QuoteDetails):
    quote_id: int


class InstallerQuoteUpdateResponse(BaseModel):
    quote: QuoteResponse


class InstallerQuoteWithdrawRequest(RequestSchema):
    quote_id: int


class InstallerQuoteWithdrawResponse(BaseModel):
    quote: QuoteResponse


class InstallerQuoteGetRequest(RequestSchema):
    quote_id: int


class InstallerQuoteGetResponse(BaseModel):
    quote: QuoteWithProjectResponse


class InstallerQuoteListRequest(RequestSchema):
    pass


class InstallerQuoteListResponse(BaseModel):
    quotes: list[QuoteWithProjectResponse]


class HomeownerQuoteListRequest(RequestSchema):
    project_id: int
    sort: QuoteSort = QuoteSort.TOTAL_PRICE


class HomeownerQuoteListResponse(BaseModel):
    quotes: list[QuoteWithInstallerResponse]


class HomeownerQuoteCountRequest(RequestSchema):
    pass


class QuoteCountResponse(BaseModel):
    project_id: int
    quote_count: int


class HomeownerQuoteCountResponse(BaseModel):
    """A project without quotes to compare has no entry."""

    counts: list[QuoteCountResponse]


class HomeownerQuoteAcceptRequest(RequestSchema):
    """`version` is the one the homeowner was shown, so an edit made since then is not accepted unseen."""

    quote_id: int
    version: int


class HomeownerQuoteAcceptResponse(BaseModel):
    quote: QuoteResponse
