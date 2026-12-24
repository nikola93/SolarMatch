from django.db.models import QuerySet

from homeowners.models import Homeowner

from .constants.project_statuses import ProjectStatus
from .constants.roof_types import RoofType
from .constants.state_codes import StateCode
from .constants.zip_codes import zip_code_is_in_state
from .errors import ProjectNotFoundError, ZipCodeNotInStateError
from .models import Project


def create_project(
    *,
    homeowner: Homeowner,
    street_address: str,
    zip_code: str,
    state: StateCode,
    average_monthly_bill_usd: int,
    roof_type: RoofType,
    note: str = "",
) -> Project:
    if not zip_code_is_in_state(zip_code, state):
        raise ZipCodeNotInStateError
    return Project.objects.create(
        homeowner=homeowner,
        street_address=street_address,
        zip_code=zip_code,
        state=state,
        average_monthly_bill_usd=average_monthly_bill_usd,
        roof_type=roof_type,
        note=note,
    )


def list_own_projects(*, homeowner: Homeowner) -> QuerySet[Project]:
    return Project.objects.filter(homeowner=homeowner).order_by("-created_at")


def get_own_project(*, homeowner: Homeowner, project_id: int) -> Project:
    project = Project.objects.filter(id=project_id, homeowner=homeowner).first()
    if project is None:
        raise ProjectNotFoundError
    return project


def list_open_projects(*, state: StateCode | None = None) -> QuerySet[Project]:
    projects = Project.objects.filter(status=ProjectStatus.OPEN).order_by("-created_at")
    if state is not None:
        projects = projects.filter(state=state)
    return projects


def get_open_project(*, project_id: int) -> Project:
    project = Project.objects.filter(id=project_id, status=ProjectStatus.OPEN).first()
    if project is None:
        raise ProjectNotFoundError
    return project
