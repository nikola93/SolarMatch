from ninja import NinjaAPI
from ninja.errors import ConfigError
from ninja.operation import Operation

from auth.guards import csrf_protect
from auth.views import router as auth_router
from homeowners.views import router as homeowners_router
from installers.views import router as installers_router
from projects.views import homeowner_router as homeowner_projects_router
from projects.views import installer_router as installer_projects_router
from quotes.views import homeowner_router as homeowner_quotes_router
from quotes.views import installer_router as installer_quotes_router

from .error_handlers import register_error_handlers


class Api(NinjaAPI):
    def get_openapi_operation_id(self, operation: Operation) -> str:
        """homeowners.projects.create -> homeownersProjectsCreate, the function name in generated clients."""
        url_name: str | None = getattr(operation, "url_name", None)
        if url_name is None:
            raise ConfigError(f"The endpoint {operation.path} has no url_name.")
        first, *rest = url_name.split(".")
        return first + "".join(word.capitalize() for word in rest)


api = Api(title="SolarMatch API", urls_namespace="api", auth=csrf_protect)
api.add_router("/auth", auth_router)
api.add_router("/homeowners", homeowners_router)
api.add_router("/homeowners", homeowner_projects_router)
api.add_router("/homeowners", homeowner_quotes_router)
api.add_router("/installers", installers_router)
api.add_router("/installers", installer_projects_router)
api.add_router("/installers", installer_quotes_router)
register_error_handlers(api)
