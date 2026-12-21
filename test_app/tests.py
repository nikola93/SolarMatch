import pytest
from django.test import Client
from django.urls import reverse

from .models import Item

pytestmark = pytest.mark.django_db


@pytest.fixture
def items() -> None:
    Item.objects.bulk_create([Item(name="Korpa"), Item(name="Kesa"), Item(name="Banana")])


def post(client: Client, name: str, body: dict | str):
    return client.post(reverse(name), body, content_type="application/json")


def names(response) -> list[str]:
    return [item["name"] for item in response.json()["items"]]


def error_types(response) -> list[str]:
    return [error["type"] for error in response.json()["errors"]]


class TestItemList:
    def test_returns_all_items_sorted_by_name(self, client, items):
        response = post(client, "items.list", {})

        assert response.status_code == 200
        assert names(response) == ["Banana", "Kesa", "Korpa"]

    def test_empty_body_is_allowed(self, client, items):
        response = post(client, "items.list", "")

        assert response.status_code == 200
        assert names(response) == ["Banana", "Kesa", "Korpa"]

    def test_no_items_returns_empty_list(self, client):
        response = post(client, "items.list", {})

        assert response.status_code == 200
        assert response.json() == {"items": []}

    def test_unknown_field_returns_400(self, client):
        response = post(client, "items.list", {"q": "pen"})

        assert response.status_code == 400
        assert error_types(response) == ["extra_forbidden"]

    def test_get_is_not_allowed(self, client):
        response = client.get(reverse("items.list"))

        assert response.status_code == 405


class TestItemSearch:
    @pytest.mark.parametrize(
        "q, expected",
        [
            ("k", ["Kesa", "Korpa"]),
            ("KES", ["Kesa"]),
            ("ana", ["Banana"]),
            ("xyz", []),
        ],
    )
    def test_filters_case_insensitively(self, client, items, q, expected):
        response = post(client, "items.search", {"q": q})

        assert response.status_code == 200
        assert names(response) == expected

    def test_response_contains_id_and_name(self, client, items):
        kesa = Item.objects.get(name="Kesa")

        response = post(client, "items.search", {"q": "kesa"})

        assert response.json() == {"items": [{"id": kesa.id, "name": "Kesa"}]}

    @pytest.mark.parametrize(
        "body, error_type",
        [
            ("", "missing"),
            ({}, "missing"),
            ({"q": ""}, "string_too_short"),
            ({"q": 5}, "string_type"),
        ],
    )
    def test_invalid_request_returns_400(self, client, body, error_type):
        response = post(client, "items.search", body)

        assert response.status_code == 400
        assert error_types(response) == [error_type]

    def test_get_is_not_allowed(self, client):
        response = client.get(reverse("items.search"))

        assert response.status_code == 405
