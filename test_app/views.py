from django.http import HttpRequest
from django.middleware.csrf import get_token
from ninja import Router

from config.schemas import ErrorResponse

from .models import Item
from .schemas import (
    CsrfRequest,
    CsrfResponse,
    ItemListRequest,
    ItemListResponse,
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
    if data and data.q:
        items = items.filter(name__icontains=data.q)
    return ItemListResponse.model_validate({"items": list(items)})
