from django.http import HttpRequest

from auth.guards import logged_in
from users.errors import WrongRoleError
from users.models import User

from .models import Homeowner


class HomeownerRequest(HttpRequest):
    """The request in a view behind `homeowner_only`."""

    auth: Homeowner


def homeowner_only(request: HttpRequest) -> Homeowner:
    user = logged_in(request)
    if user.role != User.Role.HOMEOWNER:
        raise WrongRoleError
    return user.homeowner
