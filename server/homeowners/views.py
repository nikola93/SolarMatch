from django.contrib.auth import login
from django.http import HttpRequest
from ninja import Router

from config.schemas import ErrorResponse

from .schemas import HomeownerRegisterRequest, HomeownerRegisterResponse
from .services import register_homeowner

router = Router()


@router.post(
    "/homeowners/register",
    response={200: HomeownerRegisterResponse, 400: ErrorResponse},
    url_name="homeowners.register",
)
def homeowner_register(request: HttpRequest, data: HomeownerRegisterRequest) -> HomeownerRegisterResponse:
    homeowner = register_homeowner(email=data.email, password=data.password)
    login(request, homeowner.user)
    return HomeownerRegisterResponse.model_validate({"user": homeowner.user})
