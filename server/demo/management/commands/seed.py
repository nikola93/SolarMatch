from decimal import Decimal
from typing import Any

from django.core.management.base import BaseCommand
from django.db import transaction

from homeowners.models import Homeowner
from homeowners.services import register_homeowner
from installers.models import Installer
from installers.services import register_installer
from projects.constants.project_statuses import ProjectStatus
from projects.constants.roof_types import RoofType
from projects.constants.state_codes import StateCode
from projects.services import create_project
from quotes.services import create_quote

HOMEOWNER_EMAIL = "homeowner@example.com"
PASSWORD = "solarmatch-demo"

PROJECTS = [
    ("12 Oak Street", "94110", StateCode.CA, 180, RoofType.TILE, "South-facing roof, no shade."),
    ("48 Harbor Drive", "92101", StateCode.CA, 240, RoofType.FLAT, ""),
    ("7 Pine Road", "78701", StateCode.TX, 310, RoofType.ASPHALT_SHINGLE, "Roof was replaced in 2022."),
    ("230 Mesa Avenue", "85004", StateCode.AZ, 275, RoofType.METAL, ""),
    ("15 Palm Court", "33130", StateCode.FL, 205, RoofType.TILE, "Two-storey house."),
]

INSTALLERS = [
    ("installer@example.com", "Sunworks"),
    ("installer2@example.com", "Brightside Solar"),
]

# Street address, kW, price, manufacturer, panels, warranty years, kWh a year, message.
# On 12 Oak Street the three sort orders each put a different quote first.
QUOTES = {
    "installer@example.com": [
        ("12 Oak Street", "6.40", "18500.00", "SunPower", 16, 25, 9200, "Premium panels, six weeks."),
        ("12 Oak Street", "8.00", "20000.00", "Qcells", 20, 12, 11400, "Covers the whole bill."),
        ("7 Pine Road", "9.60", "25900.00", "REC", 24, 25, 14100, ""),
    ],
    "installer2@example.com": [
        ("12 Oak Street", "6.00", "15900.00", "Canadian Solar", 15, 15, 8500, ""),
        ("7 Pine Road", "10.00", "24500.00", "Qcells", 25, 20, 14600, "Includes a monitoring app."),
    ],
}


def add_quotes(homeowner: Homeowner, installer: Installer, email: str) -> None:
    for street_address, size, price, manufacturer, panels, warranty, production, message in QUOTES[email]:
        project = homeowner.projects.filter(street_address=street_address, status=ProjectStatus.OPEN).first()
        if project is None:
            continue
        create_quote(
            installer=installer,
            project_id=project.id,
            system_size_kw=Decimal(size),
            total_price_usd=Decimal(price),
            panel_manufacturer=manufacturer,
            panel_count=panels,
            warranty_years=warranty,
            estimated_annual_production_kwh=production,
            message=message,
        )


class Command(BaseCommand):
    help = "Creates a demo homeowner with projects and two demo installers with quotes. Safe to run again."

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        homeowner = Homeowner.objects.filter(user__email=HOMEOWNER_EMAIL).first()
        if homeowner is None:
            homeowner = register_homeowner(email=HOMEOWNER_EMAIL, password=PASSWORD)

        if not homeowner.projects.exists():
            for street_address, zip_code, state, bill, roof_type, note in PROJECTS:
                create_project(
                    homeowner=homeowner,
                    street_address=street_address,
                    zip_code=zip_code,
                    state=state,
                    average_monthly_bill_usd=bill,
                    roof_type=roof_type,
                    note=note,
                )

        self.stdout.write(f"Homeowner: {HOMEOWNER_EMAIL} ({homeowner.projects.count()} projects)")

        for email, company_name in INSTALLERS:
            installer = Installer.objects.filter(user__email=email).first()
            if installer is None:
                installer = register_installer(email=email, password=PASSWORD, company_name=company_name)

            if not installer.quotes.exists():
                add_quotes(homeowner, installer, email)

            self.stdout.write(f"Installer: {email} ({installer.quotes.count()} quotes)")

        self.stdout.write(f"Password for all: {PASSWORD}")
