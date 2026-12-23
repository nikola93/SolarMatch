from django.http import HttpRequest
from ninja import NinjaAPI
from ninja.errors import HttpError
from ninja.operation import Operation
from ninja.utils import check_csrf

from auth.views import router as auth_router
from homeowners.views import router as homeowners_router
from installers.views import router as installers_router

from .error_handlers import register_error_handlers


class Api(NinjaAPI):
    def get_openapi_operation_id(self, operation: Operation) -> str:
        """/auth.login -> authLogin, which becomes the function name in generated clients."""
        first, *rest = operation.path.strip("/").split(".")
        return first + "".join(word.capitalize() for word in rest)


# Ninja exempts its views from CsrfViewMiddleware, so the check runs here instead.
def csrf_protect(request: HttpRequest) -> bool:
    if check_csrf(request):
        raise HttpError(403, "CSRF check failed")
    return True


api = Api(title="SolarMatch API", urls_namespace="api", auth=csrf_protect)
api.add_router("", auth_router)
api.add_router("", homeowners_router)
api.add_router("", installers_router)
register_error_handlers(api)
