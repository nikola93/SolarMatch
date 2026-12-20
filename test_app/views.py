from django.http import HttpRequest, JsonResponse

from .models import Item
from .schemas import ItemListResponse


def item_list(request: HttpRequest) -> JsonResponse:
    items = Item.objects.order_by("name")
    response = ItemListResponse.model_validate({"items": items})
    return JsonResponse(response.model_dump(mode="json"))
