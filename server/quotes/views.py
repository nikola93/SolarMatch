from ninja import Router

from config.schemas import ErrorResponse
from homeowners.guards import HomeownerRequest, homeowner_only
from installers.guards import InstallerRequest, installer_only

from .schemas import (
    HomeownerQuoteAcceptRequest,
    HomeownerQuoteAcceptResponse,
    HomeownerQuoteCountRequest,
    HomeownerQuoteCountResponse,
    HomeownerQuoteListRequest,
    HomeownerQuoteListResponse,
    InstallerQuoteCreateRequest,
    InstallerQuoteCreateResponse,
    InstallerQuoteGetRequest,
    InstallerQuoteGetResponse,
    InstallerQuoteListRequest,
    InstallerQuoteListResponse,
    InstallerQuoteUpdateRequest,
    InstallerQuoteUpdateResponse,
    InstallerQuoteWithdrawRequest,
    InstallerQuoteWithdrawResponse,
    QuoteCountResponse,
)
from .services import (
    accept_quote,
    count_project_quotes,
    create_quote,
    get_own_quote,
    list_own_quotes,
    list_project_quotes,
    update_quote,
    withdraw_quote,
)

homeowner_router = Router(auth=homeowner_only)
installer_router = Router(auth=installer_only)

ERRORS = {400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse}
ERRORS_WITH_404 = {**ERRORS, 404: ErrorResponse}


@installer_router.post(
    "/quotes/create",
    response={200: InstallerQuoteCreateResponse, **ERRORS_WITH_404},
    url_name="installers.quotes.create",
)
def installer_quote_create(
    request: InstallerRequest, data: InstallerQuoteCreateRequest
) -> InstallerQuoteCreateResponse:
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
    return InstallerQuoteCreateResponse.model_validate({"quote": quote})


@installer_router.post(
    "/quotes/update",
    response={200: InstallerQuoteUpdateResponse, **ERRORS_WITH_404},
    url_name="installers.quotes.update",
)
def installer_quote_update(
    request: InstallerRequest, data: InstallerQuoteUpdateRequest
) -> InstallerQuoteUpdateResponse:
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
    return InstallerQuoteUpdateResponse.model_validate({"quote": quote})


@installer_router.post(
    "/quotes/withdraw",
    response={200: InstallerQuoteWithdrawResponse, **ERRORS_WITH_404},
    url_name="installers.quotes.withdraw",
)
def installer_quote_withdraw(
    request: InstallerRequest, data: InstallerQuoteWithdrawRequest
) -> InstallerQuoteWithdrawResponse:
    quote = withdraw_quote(installer=request.auth, quote_id=data.quote_id)
    return InstallerQuoteWithdrawResponse.model_validate({"quote": quote})


@installer_router.post(
    "/quotes/get",
    response={200: InstallerQuoteGetResponse, **ERRORS_WITH_404},
    url_name="installers.quotes.get",
)
def installer_quote_get(
    request: InstallerRequest, data: InstallerQuoteGetRequest
) -> InstallerQuoteGetResponse:
    quote = get_own_quote(installer=request.auth, quote_id=data.quote_id)
    return InstallerQuoteGetResponse.model_validate({"quote": quote})


@installer_router.post(
    "/quotes/list",
    response={200: InstallerQuoteListResponse, **ERRORS},
    url_name="installers.quotes.list",
)
def installer_quote_list(
    request: InstallerRequest, data: InstallerQuoteListRequest | None = None
) -> InstallerQuoteListResponse:
    quotes = list_own_quotes(installer=request.auth)
    return InstallerQuoteListResponse.model_validate({"quotes": list(quotes)})


@homeowner_router.post(
    "/quotes/list",
    response={200: HomeownerQuoteListResponse, **ERRORS_WITH_404},
    url_name="homeowners.quotes.list",
)
def homeowner_quote_list(
    request: HomeownerRequest, data: HomeownerQuoteListRequest
) -> HomeownerQuoteListResponse:
    quotes = list_project_quotes(homeowner=request.auth, project_id=data.project_id, sort=data.sort)
    return HomeownerQuoteListResponse.model_validate({"quotes": list(quotes)})


@homeowner_router.post(
    "/quotes/count",
    response={200: HomeownerQuoteCountResponse, **ERRORS},
    url_name="homeowners.quotes.count",
)
def homeowner_quote_count(
    request: HomeownerRequest, data: HomeownerQuoteCountRequest | None = None
) -> HomeownerQuoteCountResponse:
    counts = count_project_quotes(homeowner=request.auth)
    return HomeownerQuoteCountResponse(
        counts=[
            QuoteCountResponse(project_id=project_id, quote_count=quote_count)
            for project_id, quote_count in counts.items()
        ]
    )


@homeowner_router.post(
    "/quotes/accept",
    response={200: HomeownerQuoteAcceptResponse, **ERRORS_WITH_404},
    url_name="homeowners.quotes.accept",
)
def homeowner_quote_accept(
    request: HomeownerRequest, data: HomeownerQuoteAcceptRequest
) -> HomeownerQuoteAcceptResponse:
    quote = accept_quote(homeowner=request.auth, quote_id=data.quote_id, version=data.version)
    return HomeownerQuoteAcceptResponse.model_validate({"quote": quote})
