from django.db.models import QuerySet

from homeowners.models import Homeowner

from .models import Project
from .project_statuses import ProjectStatus
from .roof_types import RoofType
from .state_codes import StateCode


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


def list_open_projects(*, state: StateCode | None = None) -> QuerySet[Project]:
    projects = Project.objects.filter(status=ProjectStatus.OPEN).order_by("-created_at")
    if state is not None:
        projects = projects.filter(state=state)
    return projects
