from django.http import HttpRequest, HttpResponse
from ninja import NinjaAPI
from ninja.errors import HttpError, ValidationError
from ninja.operation import Operation
from ninja.utils import check_csrf

from .schemas import ErrorResponse
from .views import router


class Api(NinjaAPI):
    def get_openapi_operation_id(self, operation: Operation) -> str:
        """item_search -> itemSearch, which becomes the function name in generated clients."""
        first, *rest = operation.view_func.__name__.split("_")
        return first + "".join(word.capitalize() for word in rest)


# Ninja exempts its views from CsrfViewMiddleware, so the check runs here instead.
def csrf_protect(request: HttpRequest) -> bool:
    if check_csrf(request):
        raise HttpError(403, "CSRF check failed")
    return True


api = Api(title="Django-temp API", urls_namespace="api", auth=csrf_protect)
api.add_router("", router)


@api.exception_handler(ValidationError)
def validation_error(request: HttpRequest, exc: ValidationError) -> HttpResponse:
    return api.create_response(request, ErrorResponse(errors=exc.errors), status=400)
