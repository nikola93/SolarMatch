from decimal import ROUND_HALF_UP, Decimal
from typing import Self

from django.db import models
from django.db.models import F, Q

from .constants.quote_sorts import QuoteSort
from .constants.quote_statuses import QuoteStatus


class QuoteQuerySet(models.QuerySet["Quote"]):
    def visible_to_homeowner(self) -> Self:
        """A withdrawn quote is hidden from the homeowner; every other status is shown."""
        return self.exclude(status=QuoteStatus.WITHDRAWN)

    def sorted_by(self, sort: QuoteSort) -> Self:
        match sort:
            case QuoteSort.TOTAL_PRICE:
                return self.order_by("total_price_usd", "id")
            case QuoteSort.PRICE_PER_WATT:
                return self.order_by(F("total_price_usd") / F("system_size_kw"), "id")
            case QuoteSort.WARRANTY:
                return self.order_by("-warranty_years", "total_price_usd", "id")


class Quote(models.Model):
    project = models.ForeignKey("projects.Project", on_delete=models.CASCADE, related_name="quotes")
    installer = models.ForeignKey("installers.Installer", on_delete=models.CASCADE, related_name="quotes")
    status = models.CharField(max_length=20, choices=QuoteStatus, default=QuoteStatus.PENDING)
    # Goes up by one with every edit, so an accept can say which version the homeowner saw.
    version = models.PositiveIntegerField(default=1)
    system_size_kw = models.DecimalField(max_digits=5, decimal_places=2)
    total_price_usd = models.DecimalField(max_digits=10, decimal_places=2)
    panel_manufacturer = models.CharField(max_length=100)
    panel_count = models.PositiveIntegerField()
    warranty_years = models.PositiveIntegerField()
    estimated_annual_production_kwh = models.PositiveIntegerField()
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = QuoteQuerySet.as_manager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=QuoteStatus.values), name="quotes_quote_status_valid"
            ),
            models.CheckConstraint(
                condition=Q(system_size_kw__gt=0), name="quotes_quote_system_size_kw_positive"
            ),
            models.CheckConstraint(
                condition=Q(total_price_usd__gt=0), name="quotes_quote_total_price_usd_positive"
            ),
            models.CheckConstraint(
                condition=~Q(panel_manufacturer=""), name="quotes_quote_panel_manufacturer_not_empty"
            ),
            models.CheckConstraint(condition=Q(panel_count__gt=0), name="quotes_quote_panel_count_positive"),
            models.CheckConstraint(
                condition=Q(estimated_annual_production_kwh__gt=0),
                name="quotes_quote_estimated_annual_production_kwh_positive",
            ),
            models.UniqueConstraint(
                fields=["project"],
                condition=Q(status=QuoteStatus.ACCEPTED.value),
                name="quotes_quote_one_accepted_per_project",
            ),
        ]

    def __str__(self) -> str:
        return f"Quote {self.pk} on project {self.project_id}"

    @property
    def price_per_watt_usd(self) -> Decimal:
        price_per_watt = self.total_price_usd / (self.system_size_kw * 1000)
        # Python rounds a half to the even digit unless told otherwise: 2.125 would become 2.12.
        return price_per_watt.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def project_street_address(self) -> str | None:
        """The address is handed to the installer only once this quote is accepted."""
        if self.status != QuoteStatus.ACCEPTED:
            return None
        return self.project.street_address
