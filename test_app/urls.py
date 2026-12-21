from django.urls import path
from django.views.decorators.http import require_POST

from . import views


def rpc(name, view):
    return path(f"api/{name}", require_POST(view), name=name)


urlpatterns = [
    rpc("auth.csrf", views.auth_csrf),
    rpc("items.list", views.item_list),
    rpc("items.search", views.item_search),
]
