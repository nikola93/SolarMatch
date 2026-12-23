from ninja import Router

from config.schemas import ErrorResponse
from homeowners.guards import HomeownerRequest, homeowner_only
from installers.guards import InstallerRequest, installer_only

from .schemas import (
    HomeownerProjectCreateRequest,
    HomeownerProjectCreateResponse,
    HomeownerProjectGetRequest,
    HomeownerProjectGetResponse,
    HomeownerProjectListRequest,
    HomeownerProjectListResponse,
    InstallerProjectGetRequest,
    InstallerProjectGetResponse,
    InstallerProjectListRequest,
    InstallerProjectListResponse,
)
from .services import create_project, get_open_project, get_own_project, list_open_projects, list_own_projects

homeowner_router = Router(auth=homeowner_only)
installer_router = Router(auth=installer_only)

ERRORS = {400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse}
ERRORS_WITH_404 = {**ERRORS, 404: ErrorResponse}


@homeowner_router.post(
    "/projects/create",
    response={200: HomeownerProjectCreateResponse, **ERRORS},
    url_name="homeowners.projects.create",
)
def homeowner_project_create(
    request: HomeownerRequest, data: HomeownerProjectCreateRequest
) -> HomeownerProjectCreateResponse:
    project = create_project(
        homeowner=request.auth,
        street_address=data.street_address,
        zip_code=data.zip_code,
        state=data.state,
        average_monthly_bill_usd=data.average_monthly_bill_usd,
        roof_type=data.roof_type,
        note=data.note,
    )
    return HomeownerProjectCreateResponse.model_validate({"project": project})


@homeowner_router.post(
    "/projects/list",
    response={200: HomeownerProjectListResponse, **ERRORS},
    url_name="homeowners.projects.list",
)
def homeowner_project_list(
    request: HomeownerRequest, data: HomeownerProjectListRequest | None = None
) -> HomeownerProjectListResponse:
    projects = list_own_projects(homeowner=request.auth)
    return HomeownerProjectListResponse.model_validate({"projects": list(projects)})


@homeowner_router.post(
    "/projects/get",
    response={200: HomeownerProjectGetResponse, **ERRORS_WITH_404},
    url_name="homeowners.projects.get",
)
def homeowner_project_get(
    request: HomeownerRequest, data: HomeownerProjectGetRequest
) -> HomeownerProjectGetResponse:
    project = get_own_project(homeowner=request.auth, project_id=data.project_id)
    return HomeownerProjectGetResponse.model_validate({"project": project})


@installer_router.post(
    "/projects/list",
    response={200: InstallerProjectListResponse, **ERRORS},
    url_name="installers.projects.list",
)
def installer_project_list(
    request: InstallerRequest, data: InstallerProjectListRequest
) -> InstallerProjectListResponse:
    projects = list_open_projects(state=data.state)
    return InstallerProjectListResponse.model_validate({"projects": list(projects)})


@installer_router.post(
    "/projects/get",
    response={200: InstallerProjectGetResponse, **ERRORS_WITH_404},
    url_name="installers.projects.get",
)
def installer_project_get(
    request: InstallerRequest, data: InstallerProjectGetRequest
) -> InstallerProjectGetResponse:
    project = get_open_project(project_id=data.project_id)
    return InstallerProjectGetResponse.model_validate({"project": project})
