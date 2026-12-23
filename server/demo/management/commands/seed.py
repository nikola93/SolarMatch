from typing import Any

from django.core.management.base import BaseCommand
from django.db import transaction

from homeowners.models import Homeowner
from homeowners.services import register_homeowner
from installers.models import Installer
from installers.services import register_installer
from projects.roof_types import RoofType
from projects.services import create_project
from projects.state_codes import StateCode

HOMEOWNER_EMAIL = "homeowner@example.com"
INSTALLER_EMAIL = "installer@example.com"
PASSWORD = "solarmatch-demo"

PROJECTS = [
    ("12 Oak Street", "94110", StateCode.CA, 180, RoofType.TILE, "South-facing roof, no shade."),
    ("48 Harbor Drive", "92101", StateCode.CA, 240, RoofType.FLAT, ""),
    ("7 Pine Road", "78701", StateCode.TX, 310, RoofType.ASPHALT_SHINGLE, "Roof was replaced in 2022."),
    ("230 Mesa Avenue", "85004", StateCode.AZ, 275, RoofType.METAL, ""),
    ("15 Palm Court", "33130", StateCode.FL, 205, RoofType.TILE, "Two-storey house."),
]


class Command(BaseCommand):
    help = "Creates a demo homeowner with a few projects and a demo installer. Safe to run again."

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        homeowner = Homeowner.objects.filter(user__email=HOMEOWNER_EMAIL).first()
        if homeowner is None:
            homeowner = register_homeowner(email=HOMEOWNER_EMAIL, password=PASSWORD)

        if not homeowner.projects.exists():
            for street_address, zip_code, state, bill, roof_type, note in PROJECTS:
                create_project(
                    user=homeowner.user,
                    street_address=street_address,
                    zip_code=zip_code,
                    state=state,
                    average_monthly_bill_usd=bill,
                    roof_type=roof_type,
                    note=note,
                )

        if not Installer.objects.filter(user__email=INSTALLER_EMAIL).exists():
            register_installer(email=INSTALLER_EMAIL, password=PASSWORD, company_name="Sunworks")

        self.stdout.write(f"Homeowner: {HOMEOWNER_EMAIL} ({homeowner.projects.count()} projects)")
        self.stdout.write(f"Installer: {INSTALLER_EMAIL}")
        self.stdout.write(f"Password for both: {PASSWORD}")
