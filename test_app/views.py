from django.http import HttpRequest
from django.middleware.csrf import get_token
from ninja import Router

from .models import Item
from .schemas import (
    CsrfRequest,
    CsrfResponse,
    ErrorResponse,
    ItemListRequest,
    ItemListResponse,
    ItemSearchRequest,
)

router = Router()


# No CSRF check because the client has no token yet; it only sets the cookie and changes nothing.
@router.post("/auth.csrf", response={200: CsrfResponse, 400: ErrorResponse}, url_name="auth.csrf", auth=None)
def auth_csrf(request: HttpRequest, data: CsrfRequest | None = None) -> CsrfResponse:
    get_token(request)
    return CsrfResponse()


@router.post("/items.list", response={200: ItemListResponse, 400: ErrorResponse}, url_name="items.list")
def item_list(request: HttpRequest, data: ItemListRequest | None = None) -> ItemListResponse:
    items = Item.objects.order_by("name")
    return ItemListResponse.model_validate({"items": list(items)})


@router.post("/items.search", response={200: ItemListResponse, 400: ErrorResponse}, url_name="items.search")
def item_search(request: HttpRequest, data: ItemSearchRequest) -> ItemListResponse:
    items = Item.objects.filter(name__icontains=data.q).order_by("name")
    return ItemListResponse.model_validate({"items": list(items)})
