from django.db import models

from .constants.project_statuses import ProjectStatus
from .constants.roof_types import RoofType
from .constants.state_codes import StateCode


class Project(models.Model):
    homeowner = models.ForeignKey("homeowners.Homeowner", on_delete=models.CASCADE, related_name="projects")
    status = models.CharField(max_length=20, choices=ProjectStatus, default=ProjectStatus.OPEN)
    street_address = models.CharField(max_length=200)
    zip_code = models.CharField(max_length=5)
    state = models.CharField(max_length=2, choices=StateCode)
    average_monthly_bill_usd = models.PositiveIntegerField()
    roof_type = models.CharField(max_length=20, choices=RoofType)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=ProjectStatus.values), name="projects_project_status_valid"
            ),
            models.CheckConstraint(
                condition=~models.Q(street_address=""), name="projects_project_street_address_not_empty"
            ),
            models.CheckConstraint(
                condition=models.Q(zip_code__regex=r"^[0-9]{5}$"), name="projects_project_zip_code_valid"
            ),
            models.CheckConstraint(
                condition=models.Q(state__in=StateCode.values), name="projects_project_state_valid"
            ),
            models.CheckConstraint(
                condition=models.Q(average_monthly_bill_usd__gt=0),
                name="projects_project_average_monthly_bill_usd_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(roof_type__in=RoofType.values), name="projects_project_roof_type_valid"
            ),
        ]

    def __str__(self) -> str:
        return f"{self.street_address}, {self.state} {self.zip_code}"
