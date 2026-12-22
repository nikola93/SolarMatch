from django.http import HttpRequest
from django.middleware.csrf import get_token
from ninja import Router

from config.schemas import ErrorResponse

from .schemas import CsrfRequest, CsrfResponse

router = Router()


# No CSRF check because the client has no token yet; it only sets the cookie and changes nothing.
@router.post("/auth.csrf", response={200: CsrfResponse, 400: ErrorResponse}, url_name="auth.csrf", auth=None)
def auth_csrf(request: HttpRequest, data: CsrfRequest | None = None) -> CsrfResponse:
    get_token(request)
    return CsrfResponse()
