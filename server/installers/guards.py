from django.http import HttpRequest

from auth.guards import logged_in
from users.errors import WrongRoleError
from users.models import User

from .models import Installer


class InstallerRequest(HttpRequest):
    """The request in a view behind `installer_only`."""

    auth: Installer


def installer_only(request: HttpRequest) -> Installer:
    user = logged_in(request)
    if user.role != User.Role.INSTALLER:
        raise WrongRoleError
    return user.installer
