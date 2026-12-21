from django.http import HttpRequest
from django.middleware.csrf import get_token
from ninja import Router

from .models import Item
from .schemas import (
    CsrfRequest,
    CsrfResponse,
    ItemListRequest,
    ItemListResponse,
    ItemSearchRequest,
)

router = Router()


# No CSRF check because the client has no token yet; it only sets the cookie and changes nothing.
@router.post("/auth.csrf", response=CsrfResponse, url_name="auth.csrf", auth=None)
def auth_csrf(request: HttpRequest, data: CsrfRequest | None = None) -> CsrfResponse:
    get_token(request)
    return CsrfResponse()


@router.post("/items.list", response=ItemListResponse, url_name="items.list")
def item_list(request: HttpRequest, data: ItemListRequest | None = None) -> ItemListResponse:
    items = Item.objects.order_by("name")
    return ItemListResponse.model_validate({"items": list(items)})


@router.post("/items.search", response=ItemListResponse, url_name="items.search")
def item_search(request: HttpRequest, data: ItemSearchRequest) -> ItemListResponse:
    items = Item.objects.filter(name__icontains=data.q).order_by("name")
    return ItemListResponse.model_validate({"items": list(items)})
