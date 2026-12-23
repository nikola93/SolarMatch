from django.http import HttpRequest, HttpResponse
from ninja import NinjaAPI
from ninja.errors import ValidationError

from auth.errors import InvalidCredentialsError, NotAuthenticatedError
from users.errors import EmailTakenError, WeakPasswordError, WrongRoleError

from .schemas import ErrorDetail, ErrorResponse


def error(code: str, msg: str, field: str | None = None) -> ErrorDetail:
    loc: list[str | int] = ["body", "data"]
    if field:
        loc.append(field)
    return ErrorDetail(type=code, loc=loc, msg=msg)


def register_error_handlers(api: NinjaAPI) -> None:
    def error_response(request: HttpRequest, status: int, *errors: ErrorDetail) -> HttpResponse:
        return api.create_response(request, ErrorResponse(errors=list(errors)), status=status)

    @api.exception_handler(ValidationError)
    def validation_error(request: HttpRequest, exc: ValidationError) -> HttpResponse:
        return error_response(request, 400, *(ErrorDetail.model_validate(e) for e in exc.errors))

    @api.exception_handler(EmailTakenError)
    def email_taken(request: HttpRequest, exc: EmailTakenError) -> HttpResponse:
        return error_response(
            request, 400, error("email_taken", "A user with this email already exists.", "email")
        )

    @api.exception_handler(WeakPasswordError)
    def weak_password(request: HttpRequest, exc: WeakPasswordError) -> HttpResponse:
        return error_response(request, 400, *(error(p.code, p.message, "password") for p in exc.problems))

    @api.exception_handler(InvalidCredentialsError)
    def invalid_credentials(request: HttpRequest, exc: InvalidCredentialsError) -> HttpResponse:
        return error_response(request, 401, error("invalid_credentials", "Wrong email or password."))

    @api.exception_handler(NotAuthenticatedError)
    def not_authenticated(request: HttpRequest, exc: NotAuthenticatedError) -> HttpResponse:
        return error_response(request, 401, error("not_authenticated", "You are not logged in."))

    @api.exception_handler(WrongRoleError)
    def wrong_role(request: HttpRequest, exc: WrongRoleError) -> HttpResponse:
        return error_response(request, 403, error("wrong_role", "Your account cannot do this."))
