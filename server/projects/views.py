from ninja import Router

from auth.guards import AuthenticatedRequest, logged_in
from config.schemas import ErrorResponse

from .schemas import ProjectCreateRequest, ProjectCreateResponse, ProjectListRequest, ProjectListResponse
from .services import create_project, list_projects

router = Router(auth=logged_in)


@router.post(
    "/projects.create",
    response={200: ProjectCreateResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
    url_name="projects.create",
)
def project_create(request: AuthenticatedRequest, data: ProjectCreateRequest) -> ProjectCreateResponse:
    project = create_project(
        user=request.auth,
        street_address=data.street_address,
        zip_code=data.zip_code,
        state=data.state,
        average_monthly_bill_usd=data.average_monthly_bill_usd,
        roof_type=data.roof_type,
        note=data.note,
    )
    return ProjectCreateResponse.model_validate({"project": project})


@router.post(
    "/projects.list",
    response={200: ProjectListResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
    url_name="projects.list",
)
def project_list(request: AuthenticatedRequest, data: ProjectListRequest) -> ProjectListResponse:
    projects = list_projects(user=request.auth, state=data.state)
    return ProjectListResponse.model_validate({"projects": list(projects)})
