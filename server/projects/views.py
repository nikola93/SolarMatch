from ninja import Router

from auth.guards import logged_in
from config.schemas import ErrorResponse
from homeowners.guards import HomeownerRequest, homeowner_only
from installers.guards import InstallerRequest, installer_only

from .schemas import (
    ProjectCreateRequest,
    ProjectCreateResponse,
    ProjectListRequest,
    ProjectListResponse,
    ProjectMineRequest,
    ProjectMineResponse,
)
from .services import create_project, list_open_projects, list_own_projects

router = Router(auth=logged_in)


@router.post(
    "/projects.create",
    response={200: ProjectCreateResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
    url_name="projects.create",
    auth=homeowner_only,
)
def project_create(request: HomeownerRequest, data: ProjectCreateRequest) -> ProjectCreateResponse:
    project = create_project(
        homeowner=request.auth,
        street_address=data.street_address,
        zip_code=data.zip_code,
        state=data.state,
        average_monthly_bill_usd=data.average_monthly_bill_usd,
        roof_type=data.roof_type,
        note=data.note,
    )
    return ProjectCreateResponse.model_validate({"project": project})


@router.post(
    "/projects.mine",
    response={200: ProjectMineResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
    url_name="projects.mine",
    auth=homeowner_only,
)
def project_mine(request: HomeownerRequest, data: ProjectMineRequest | None = None) -> ProjectMineResponse:
    projects = list_own_projects(homeowner=request.auth)
    return ProjectMineResponse.model_validate({"projects": list(projects)})


@router.post(
    "/projects.list",
    response={200: ProjectListResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
    url_name="projects.list",
    auth=installer_only,
)
def project_list(request: InstallerRequest, data: ProjectListRequest) -> ProjectListResponse:
    projects = list_open_projects(state=data.state)
    return ProjectListResponse.model_validate({"projects": list(projects)})
