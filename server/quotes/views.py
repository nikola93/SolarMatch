from ninja import Router

from auth.guards import logged_in
from config.schemas import ErrorResponse
from homeowners.guards import HomeownerRequest, homeowner_only
from installers.guards import InstallerRequest, installer_only

from .schemas import (
    QuoteAcceptRequest,
    QuoteAcceptResponse,
    QuoteCreateRequest,
    QuoteCreateResponse,
    QuoteListRequest,
    QuoteListResponse,
    QuoteMineRequest,
    QuoteMineResponse,
    QuoteUpdateRequest,
    QuoteUpdateResponse,
    QuoteWithdrawRequest,
    QuoteWithdrawResponse,
)
from .services import (
    accept_quote,
    create_quote,
    list_own_quotes,
    list_project_quotes,
    update_quote,
    withdraw_quote,
)

router = Router(auth=logged_in)

ERRORS = {400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse}


@router.post(
    "/quotes/create",
    response={200: QuoteCreateResponse, **ERRORS},
    url_name="quotes.create",
    auth=installer_only,
)
def quote_create(request: InstallerRequest, data: QuoteCreateRequest) -> QuoteCreateResponse:
    quote = create_quote(
        installer=request.auth,
        project_id=data.project_id,
        system_size_kw=data.system_size_kw,
        total_price_usd=data.total_price_usd,
        panel_manufacturer=data.panel_manufacturer,
        panel_count=data.panel_count,
        warranty_years=data.warranty_years,
        estimated_annual_production_kwh=data.estimated_annual_production_kwh,
        message=data.message,
    )
    return QuoteCreateResponse.model_validate({"quote": quote})


@router.post(
    "/quotes/update",
    response={200: QuoteUpdateResponse, **ERRORS},
    url_name="quotes.update",
    auth=installer_only,
)
def quote_update(request: InstallerRequest, data: QuoteUpdateRequest) -> QuoteUpdateResponse:
    quote = update_quote(
        installer=request.auth,
        quote_id=data.quote_id,
        system_size_kw=data.system_size_kw,
        total_price_usd=data.total_price_usd,
        panel_manufacturer=data.panel_manufacturer,
        panel_count=data.panel_count,
        warranty_years=data.warranty_years,
        estimated_annual_production_kwh=data.estimated_annual_production_kwh,
        message=data.message,
    )
    return QuoteUpdateResponse.model_validate({"quote": quote})


@router.post(
    "/quotes/withdraw",
    response={200: QuoteWithdrawResponse, **ERRORS},
    url_name="quotes.withdraw",
    auth=installer_only,
)
def quote_withdraw(request: InstallerRequest, data: QuoteWithdrawRequest) -> QuoteWithdrawResponse:
    quote = withdraw_quote(installer=request.auth, quote_id=data.quote_id)
    return QuoteWithdrawResponse.model_validate({"quote": quote})


@router.post(
    "/quotes/mine",
    response={200: QuoteMineResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
    url_name="quotes.mine",
    auth=installer_only,
)
def quote_mine(request: InstallerRequest, data: QuoteMineRequest | None = None) -> QuoteMineResponse:
    quotes = list_own_quotes(installer=request.auth)
    return QuoteMineResponse.model_validate({"quotes": list(quotes)})


@router.post(
    "/quotes/list", response={200: QuoteListResponse, **ERRORS}, url_name="quotes.list", auth=homeowner_only
)
def quote_list(request: HomeownerRequest, data: QuoteListRequest) -> QuoteListResponse:
    quotes = list_project_quotes(homeowner=request.auth, project_id=data.project_id, sort=data.sort)
    return QuoteListResponse.model_validate({"quotes": list(quotes)})


@router.post(
    "/quotes/accept",
    response={200: QuoteAcceptResponse, **ERRORS},
    url_name="quotes.accept",
    auth=homeowner_only,
)
def quote_accept(request: HomeownerRequest, data: QuoteAcceptRequest) -> QuoteAcceptResponse:
    quote = accept_quote(homeowner=request.auth, quote_id=data.quote_id)
    return QuoteAcceptResponse.model_validate({"quote": quote})
