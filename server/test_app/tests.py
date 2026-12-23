import pytest

from config.testing import error_types, post, url

from .models import Item

pytestmark = pytest.mark.django_db


@pytest.fixture
def items() -> None:
    Item.objects.bulk_create([Item(name="Korpa"), Item(name="Kesa"), Item(name="Banana")])


def names(response) -> list[str]:
    return [item["name"] for item in response.json()["items"]]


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

    @pytest.mark.parametrize(
        "q, expected",
        [
            ("k", ["Kesa", "Korpa"]),
            ("KES", ["Kesa"]),
            ("ana", ["Banana"]),
            ("xyz", []),
            ("", ["Banana", "Kesa", "Korpa"]),
        ],
    )
    def test_q_filters_case_insensitively(self, client, items, q, expected):
        response = post(client, "items.list", {"q": q})

        assert response.status_code == 200
        assert names(response) == expected

    def test_response_contains_id_and_name(self, client, items):
        kesa = Item.objects.get(name="Kesa")

        response = post(client, "items.list", {"q": "kesa"})

        assert response.json() == {"items": [{"id": kesa.id, "name": "Kesa"}]}

    @pytest.mark.parametrize(
        "body, error_type",
        [
            ({"x": 1}, "extra_forbidden"),
            ({"q": 5}, "string_type"),
        ],
    )
    def test_invalid_request_returns_400(self, client, body, error_type):
        response = post(client, "items.list", body)

        assert response.status_code == 400
        assert error_types(response) == [error_type]

    def test_get_is_not_allowed(self, client):
        response = client.get(url("items.list"))

        assert response.status_code == 405


class TestOpenapi:
    def test_every_operation_declares_the_error_response(self, client):
        spec = client.get(url("openapi-json")).json()

        for path, operations in spec["paths"].items():
            schema = operations["post"]["responses"]["400"]["content"]["application/json"]["schema"]
            assert schema == {"$ref": "#/components/schemas/ErrorResponse"}, path
