import pytest
from django.test import Client

from config.testing import error_types, post, url

pytestmark = pytest.mark.django_db


@pytest.fixture
def csrf_client() -> Client:
    return Client(enforce_csrf_checks=True)


class TestAuthCsrf:
    def test_sets_csrf_cookie(self, csrf_client):
        response = post(csrf_client, "auth.csrf", {})

        assert response.status_code == 200
        assert response.json() == {}
        assert response.cookies["csrftoken"].value

    def test_unknown_field_returns_400(self, csrf_client):
        response = post(csrf_client, "auth.csrf", {"x": 1})

        assert response.status_code == 400
        assert error_types(response) == ["extra_forbidden"]

    def test_get_is_not_allowed(self, client):
        response = client.get(url("auth.csrf"))

        assert response.status_code == 405

    def test_post_without_token_is_rejected(self, csrf_client):
        post(csrf_client, "auth.csrf", {})

        response = post(csrf_client, "items.list", {})

        assert response.status_code == 403

    def test_post_with_token_is_accepted(self, csrf_client):
        token = post(csrf_client, "auth.csrf", {}).cookies["csrftoken"].value

        response = csrf_client.post(
            url("items.list"), {}, content_type="application/json", headers={"X-CSRFToken": token}
        )

        assert response.status_code == 200
