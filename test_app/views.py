import json

from django.http import HttpRequest, HttpResponse
from pydantic import ValidationError

from .models import Item
from .schemas import ErrorResponse, ItemListRequest, ItemListResponse, ItemSearchRequest


def validation_error_response(e: ValidationError) -> HttpResponse:
    error = ErrorResponse(errors=json.loads(e.json(include_url=False, include_input=False)))
    return HttpResponse(error.model_dump_json(), content_type="application/json", status=400)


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
