from django.contrib.auth import login
from django.http import HttpRequest
from ninja import Router

from config.schemas import ErrorResponse

from .schemas import InstallerRegisterRequest, InstallerRegisterResponse
from .services import register_installer

router = Router()


@router.post(
    "/installers.register",
    response={200: InstallerRegisterResponse, 400: ErrorResponse},
    url_name="installers.register",
)
def installer_register(request: HttpRequest, data: InstallerRegisterRequest) -> InstallerRegisterResponse:
    installer = register_installer(email=data.email, password=data.password, company_name=data.company_name)
    login(request, installer.user)
    return InstallerRegisterResponse.model_validate({"user": installer.user})
