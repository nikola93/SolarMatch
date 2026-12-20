from django.http import HttpRequest, HttpResponse

from .models import Item
from .schemas import ItemListResponse


def item_list(request: HttpRequest) -> HttpResponse:
    items = list(Item.objects.order_by("name"))
    response = ItemListResponse.model_validate({"items": items})
    return HttpResponse(response.model_dump_json(), content_type="application/json")
