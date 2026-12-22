from django.http import HttpRequest, HttpResponse
from ninja import NinjaAPI
from ninja.errors import HttpError, ValidationError
from ninja.operation import Operation
from ninja.utils import check_csrf

from auth.views import router as auth_router
from test_app.views import router as items_router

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


api = Api(title="Django-temp API", urls_namespace="api", auth=csrf_protect)
api.add_router("", auth_router)
api.add_router("", items_router)


@api.exception_handler(ValidationError)
def validation_error(request: HttpRequest, exc: ValidationError) -> HttpResponse:
    return api.create_response(request, ErrorResponse(errors=exc.errors), status=400)
