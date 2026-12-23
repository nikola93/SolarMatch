from typing import Any

from django.http import HttpRequest, HttpResponse
from ninja import NinjaAPI
from ninja.errors import HttpError, ValidationError
from ninja.operation import Operation
from ninja.utils import check_csrf

from auth.views import router as auth_router
from test_app.views import router as items_router
from users.errors import EmailTakenError, WeakPasswordError

from .schemas import ErrorResponse


class Api(NinjaAPI):
    def get_openapi_operation_id(self, operation: Operation) -> str:
        """/items.list -> itemsList, which becomes the function name in generated clients."""
        first, *rest = operation.path.strip("/").split(".")
        return first + "".join(word.capitalize() for word in rest)


# Ninja exempts its views from CsrfViewMiddleware, so the check runs here instead.
def csrf_protect(request: HttpRequest) -> bool:
    if check_csrf(request):
        raise HttpError(403, "CSRF check failed")
    return True


api = Api(title="SolarMatch API", urls_namespace="api", auth=csrf_protect)
api.add_router("", auth_router)
api.add_router("", items_router)


def error_response(request: HttpRequest, status: int, *errors: dict[str, Any]) -> HttpResponse:
    return api.create_response(request, ErrorResponse(errors=list(errors)), status=status)


def error(code: str, msg: str, field: str | None = None) -> dict[str, Any]:
    """An entry in the same shape as Pydantic's validation errors."""
    loc = ["body", "data", field] if field else ["body", "data"]
    return {"type": code, "loc": loc, "msg": msg}


@api.exception_handler(ValidationError)
def validation_error(request: HttpRequest, exc: ValidationError) -> HttpResponse:
    return error_response(request, 400, *exc.errors)


@api.exception_handler(EmailTakenError)
def email_taken(request: HttpRequest, exc: EmailTakenError) -> HttpResponse:
    return error_response(
        request, 400, error("email_taken", "A user with this email already exists.", "email")
    )


@api.exception_handler(WeakPasswordError)
def weak_password(request: HttpRequest, exc: WeakPasswordError) -> HttpResponse:
    return error_response(request, 400, *(error(p.code, p.message, "password") for p in exc.problems))
