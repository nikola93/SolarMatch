import json

from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from pydantic import ValidationError

from .models import Item
from .schemas import (
    CsrfRequest,
    CsrfResponse,
    ErrorResponse,
    ItemListRequest,
    ItemListResponse,
    ItemSearchRequest,
)


def validation_error_response(e: ValidationError) -> HttpResponse:
    error = ErrorResponse(errors=json.loads(e.json(include_url=False, include_input=False)))
    return HttpResponse(error.model_dump_json(), content_type="application/json", status=400)


# Exempt because the client has no token yet; it only sets the cookie and changes nothing.
@csrf_exempt
@ensure_csrf_cookie
def auth_csrf(request: HttpRequest) -> HttpResponse:
    try:
        CsrfRequest.model_validate_json(request.body or b"{}")
    except ValidationError as e:
        return validation_error_response(e)

    return HttpResponse(CsrfResponse().model_dump_json(), content_type="application/json")


def item_list(request: HttpRequest) -> HttpResponse:
    try:
        ItemListRequest.model_validate_json(request.body or b"{}")
    except ValidationError as e:
        return validation_error_response(e)

    items = Item.objects.order_by("name")
    response = ItemListResponse.model_validate({"items": list(items)})
    return HttpResponse(response.model_dump_json(), content_type="application/json")


def item_search(request: HttpRequest) -> HttpResponse:
    try:
        data = ItemSearchRequest.model_validate_json(request.body or b"{}")
    except ValidationError as e:
        return validation_error_response(e)

    items = Item.objects.filter(name__icontains=data.q).order_by("name")
    response = ItemListResponse.model_validate({"items": list(items)})
    return HttpResponse(response.model_dump_json(), content_type="application/json")
