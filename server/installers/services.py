from django.db import transaction

from users.models import User
from users.services import register_user

from .models import Installer


@transaction.atomic
def register_installer(*, email: str, password: str, company_name: str) -> Installer:
    user = register_user(email=email, password=password, role=User.Role.INSTALLER)
    return Installer.objects.create(user=user, company_name=company_name)
