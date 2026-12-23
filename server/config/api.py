from ninja import NinjaAPI
from ninja.operation import Operation

from auth.guards import csrf_protect
from auth.views import router as auth_router
from homeowners.views import router as homeowners_router
from installers.views import router as installers_router
from projects.views import router as projects_router
from quotes.views import router as quotes_router

from .error_handlers import register_error_handlers


class Api(NinjaAPI):
    def get_openapi_operation_id(self, operation: Operation) -> str:
        """/auth.login -> authLogin, which becomes the function name in generated clients."""
        first, *rest = operation.path.strip("/").split(".")
        return first + "".join(word.capitalize() for word in rest)


api = Api(title="SolarMatch API", urls_namespace="api", auth=csrf_protect)
api.add_router("", auth_router)
api.add_router("", homeowners_router)
api.add_router("", installers_router)
api.add_router("", projects_router)
api.add_router("", quotes_router)
register_error_handlers(api)
