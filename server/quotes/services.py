from decimal import Decimal

from django.db import transaction
from django.db.models import Count, QuerySet
from django.utils import timezone

from homeowners.models import Homeowner
from installers.models import Installer
from projects.constants.project_statuses import ProjectStatus
from projects.errors import ProjectClosedError, ProjectNotFoundError
from projects.models import Project
from projects.services import get_own_project

from .constants.quote_sorts import QuoteSort
from .constants.quote_statuses import QuoteStatus
from .errors import QuoteChangedError, QuoteNotFoundError, QuoteNotPendingError
from .models import Quote


def _lock_own_pending_quote(*, installer: Installer, quote_id: int) -> Quote:
    quote = Quote.objects.select_for_update().filter(id=quote_id, installer=installer).first()
    if quote is None:
        raise QuoteNotFoundError
    if quote.status != QuoteStatus.PENDING:
        raise QuoteNotPendingError
    return quote


@transaction.atomic
def create_quote(
    *,
    installer: Installer,
    project_id: int,
    system_size_kw: Decimal,
    total_price_usd: Decimal,
    panel_manufacturer: str,
    panel_count: int,
    warranty_years: int,
    estimated_annual_production_kwh: int,
    message: str = "",
) -> Quote:
    # Locked so that the project cannot be closed while the quote is being added.
    project = Project.objects.select_for_update().filter(id=project_id).first()
    if project is None:
        raise ProjectNotFoundError
    if project.status != ProjectStatus.OPEN:
        raise ProjectClosedError
    quote = Quote.objects.create(
        project=project,
        installer=installer,
        system_size_kw=system_size_kw,
        total_price_usd=total_price_usd,
        panel_manufacturer=panel_manufacturer,
        panel_count=panel_count,
        warranty_years=warranty_years,
        estimated_annual_production_kwh=estimated_annual_production_kwh,
        message=message,
    )
    # Reloaded so that the decimals have the stored number of places: 18500 becomes 18500.00.
    quote.refresh_from_db()
    return quote


@transaction.atomic
def update_quote(
    *,
    installer: Installer,
    quote_id: int,
    system_size_kw: Decimal,
    total_price_usd: Decimal,
    panel_manufacturer: str,
    panel_count: int,
    warranty_years: int,
    estimated_annual_production_kwh: int,
    message: str = "",
) -> Quote:
    quote = _lock_own_pending_quote(installer=installer, quote_id=quote_id)
    quote.system_size_kw = system_size_kw
    quote.total_price_usd = total_price_usd
    quote.panel_manufacturer = panel_manufacturer
    quote.panel_count = panel_count
    quote.warranty_years = warranty_years
    quote.estimated_annual_production_kwh = estimated_annual_production_kwh
    quote.message = message
    quote.version += 1
    quote.save()
    quote.refresh_from_db()
    return quote


@transaction.atomic
def withdraw_quote(*, installer: Installer, quote_id: int) -> Quote:
    quote = _lock_own_pending_quote(installer=installer, quote_id=quote_id)
    quote.status = QuoteStatus.WITHDRAWN
    quote.save()
    return quote


def get_own_quote(*, installer: Installer, quote_id: int) -> Quote:
    quote = Quote.objects.filter(id=quote_id, installer=installer).select_related("project").first()
    if quote is None:
        raise QuoteNotFoundError
    return quote


def list_own_quotes(*, installer: Installer) -> QuerySet[Quote]:
    return Quote.objects.filter(installer=installer).select_related("project").order_by("-created_at")


def list_project_quotes(*, homeowner: Homeowner, project_id: int, sort: QuoteSort) -> QuerySet[Quote]:
    project = get_own_project(homeowner=homeowner, project_id=project_id)
    return (
        Quote.objects.visible_to_homeowner()
        .sorted_by(sort)
        .filter(project=project)
        .select_related("installer")
    )


def count_project_quotes(*, homeowner: Homeowner) -> dict[int, int]:
    """The number of quotes to compare, by project id. A project of the homeowner without any is left out."""
    rows = (
        Quote.objects.visible_to_homeowner()
        .filter(project__homeowner=homeowner)
        .values("project_id")
        .annotate(quote_count=Count("id"))
    )
    return {row["project_id"]: row["quote_count"] for row in rows}


@transaction.atomic
def accept_quote(*, homeowner: Homeowner, quote_id: int, version: int) -> Quote:
    # The project row is the lock that makes two accepts on one project wait for each other.
    project = (
        Project.objects.select_for_update(of=("self",))
        .filter(homeowner=homeowner, quotes__id=quote_id)
        .first()
    )
    if project is None:
        raise QuoteNotFoundError
    quote = Quote.objects.select_for_update().get(id=quote_id)
    if quote.status != QuoteStatus.PENDING:
        raise QuoteNotPendingError
    # The homeowner agreed to the version they were shown, not to an edit made since.
    if quote.version != version:
        raise QuoteChangedError

    quote.status = QuoteStatus.ACCEPTED
    quote.save()
    Quote.objects.filter(project=project, status=QuoteStatus.PENDING).update(
        status=QuoteStatus.DECLINED, updated_at=timezone.now()
    )
    project.status = ProjectStatus.CLOSED
    project.save()
    return quote
