from django.db import transaction

from users.models import User
from users.services import register_user

from .models import Homeowner


@transaction.atomic
def register_homeowner(*, email: str, password: str) -> Homeowner:
    user = register_user(email=email, password=password, role=User.Role.HOMEOWNER)
    return Homeowner.objects.create(user=user)
