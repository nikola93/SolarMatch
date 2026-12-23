from django.http import HttpRequest
from ninja.errors import HttpError
from ninja.utils import check_csrf

from users.models import User

from .errors import NotAuthenticatedError


class AuthenticatedRequest(HttpRequest):
    """The request in a view behind `logged_in`. Ninja stores what the guard returned in `auth`."""

    auth: User


# Ninja exempts its views from CsrfViewMiddleware, so the check runs here instead.
def csrf_protect(request: HttpRequest) -> bool:
    if check_csrf(request):
        raise HttpError(403, "CSRF check failed")
    return True


# An endpoint's own auth replaces the API-wide one, so the CSRF check is repeated here.
def logged_in(request: HttpRequest) -> User:
    csrf_protect(request)
    if not isinstance(request.user, User):
        raise NotAuthenticatedError
    return request.user
