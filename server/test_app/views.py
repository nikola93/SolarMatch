from django.http import HttpRequest
from ninja import Router

from config.schemas import ErrorResponse

from .models import Item
from .schemas import ItemListRequest, ItemListResponse

router = Router()


@router.post("/items.list", response={200: ItemListResponse, 400: ErrorResponse}, url_name="items.list")
def item_list(request: HttpRequest, data: ItemListRequest | None = None) -> ItemListResponse:
    items = Item.objects.order_by("name")
    if data and data.q:
        items = items.filter(name__icontains=data.q)
    return ItemListResponse.model_validate({"items": list(items)})
