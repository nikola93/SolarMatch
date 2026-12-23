from django.db.models import QuerySet

from users.errors import WrongRoleError
from users.models import User

from .models import Project
from .roof_types import RoofType
from .state_codes import StateCode


def create_project(
    *,
    user: User,
    street_address: str,
    zip_code: str,
    state: StateCode,
    average_monthly_bill_usd: int,
    roof_type: RoofType,
    note: str = "",
) -> Project:
    if user.role != User.Role.HOMEOWNER:
        raise WrongRoleError
    return Project.objects.create(
        homeowner=user.homeowner,
        street_address=street_address,
        zip_code=zip_code,
        state=state,
        average_monthly_bill_usd=average_monthly_bill_usd,
        roof_type=roof_type,
        note=note,
    )


def list_projects(*, user: User, state: StateCode | None = None) -> QuerySet[Project]:
    if user.role != User.Role.INSTALLER:
        raise WrongRoleError
    projects = Project.objects.order_by("-created_at")
    if state is not None:
        projects = projects.filter(state=state)
    return projects
