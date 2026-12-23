from django.contrib.auth import authenticate, login, logout
from django.http import HttpRequest
from django.middleware.csrf import get_token
from ninja import Router

from config.schemas import ErrorResponse

from .errors import InvalidCredentialsError, NotAuthenticatedError
from .schemas import (
    CsrfRequest,
    CsrfResponse,
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    LogoutResponse,
    MeRequest,
    MeResponse,
)

router = Router()


# No CSRF check because the client has no token yet; it only sets the cookie and changes nothing.
@router.post("/auth.csrf", response={200: CsrfResponse, 400: ErrorResponse}, url_name="auth.csrf", auth=None)
def auth_csrf(request: HttpRequest, data: CsrfRequest | None = None) -> CsrfResponse:
    get_token(request)
    return CsrfResponse()


@router.post(
    "/auth.login",
    response={200: LoginResponse, 400: ErrorResponse, 401: ErrorResponse},
    url_name="auth.login",
)
def auth_login(request: HttpRequest, data: LoginRequest) -> LoginResponse:
    user = authenticate(request, email=data.email, password=data.password)
    if user is None:
        raise InvalidCredentialsError
    login(request, user)
    return LoginResponse.model_validate({"user": user})


@router.post("/auth.logout", response={200: LogoutResponse, 400: ErrorResponse}, url_name="auth.logout")
def auth_logout(request: HttpRequest, data: LogoutRequest | None = None) -> LogoutResponse:
    logout(request)
    return LogoutResponse()


@router.post(
    "/auth.me",
    response={200: MeResponse, 400: ErrorResponse, 401: ErrorResponse},
    url_name="auth.me",
)
def auth_me(request: HttpRequest, data: MeRequest | None = None) -> MeResponse:
    if not request.user.is_authenticated:
        raise NotAuthenticatedError
    return MeResponse.model_validate({"user": request.user})
