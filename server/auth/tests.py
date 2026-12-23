import pytest
from django.contrib.auth import SESSION_KEY
from django.test import Client

from config.testing import error_types, post, url
from users.models import User

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery"


@pytest.fixture
def csrf_client() -> Client:
    return Client(enforce_csrf_checks=True)


@pytest.fixture
def user() -> User:
    return User.objects.create_user(email="ana@example.com", password=PASSWORD, role=User.Role.HOMEOWNER)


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

        response = post(csrf_client, "auth.logout", {})

        assert response.status_code == 403

    def test_post_with_token_is_accepted(self, csrf_client):
        token = post(csrf_client, "auth.csrf", {}).cookies["csrftoken"].value

        response = csrf_client.post(
            url("auth.logout"), {}, content_type="application/json", headers={"X-CSRFToken": token}
        )

        assert response.status_code == 200


class TestAuthLogin:
    def test_logs_in_and_returns_the_user(self, client, user):
        response = post(client, "auth.login", {"email": "ana@example.com", "password": PASSWORD})

        assert response.status_code == 200
        assert response.json() == {"user": {"id": user.id, "email": "ana@example.com", "role": "homeowner"}}
        assert client.session[SESSION_KEY] == str(user.id)

    def test_email_is_case_insensitive(self, client, user):
        response = post(client, "auth.login", {"email": "Ana@Example.com", "password": PASSWORD})

        assert response.status_code == 200

    @pytest.mark.parametrize(
        "email, password",
        [
            ("ana@example.com", "wrong-password"),
            ("nobody@example.com", PASSWORD),
        ],
    )
    def test_wrong_credentials_return_401(self, client, user, email, password):
        response = post(client, "auth.login", {"email": email, "password": password})

        assert response.status_code == 401
        assert error_types(response) == ["invalid_credentials"]
        assert SESSION_KEY not in client.session

    @pytest.mark.parametrize(
        "body, error_type",
        [
            ({"email": "ana@example.com"}, "missing"),
            ({"email": "not-an-email", "password": PASSWORD}, "value_error"),
            ({"email": "ana@example.com", "password": PASSWORD, "x": 1}, "extra_forbidden"),
        ],
    )
    def test_invalid_request_returns_400(self, client, user, body, error_type):
        response = post(client, "auth.login", body)

        assert response.status_code == 400
        assert error_types(response) == [error_type]

    def test_without_csrf_token_is_rejected(self, csrf_client, user):
        response = post(csrf_client, "auth.login", {"email": "ana@example.com", "password": PASSWORD})

        assert response.status_code == 403
        assert SESSION_KEY not in csrf_client.session

    def test_rotates_the_csrf_token(self, csrf_client, user):
        token = post(csrf_client, "auth.csrf", {}).cookies["csrftoken"].value

        response = post(
            csrf_client,
            "auth.login",
            {"email": "ana@example.com", "password": PASSWORD},
            headers={"X-CSRFToken": token},
        )

        assert response.status_code == 200
        assert response.cookies["csrftoken"].value != token


class TestAuthLogout:
    def test_logs_out(self, client, user):
        client.force_login(user)

        response = post(client, "auth.logout", {})

        assert response.status_code == 200
        assert response.json() == {}
        assert SESSION_KEY not in client.session

    def test_is_allowed_when_not_logged_in(self, client):
        response = post(client, "auth.logout", {})

        assert response.status_code == 200

    def test_get_is_not_allowed(self, client):
        response = client.get(url("auth.logout"))

        assert response.status_code == 405


class TestAuthMe:
    def test_returns_the_logged_in_user(self, client, user):
        client.force_login(user)

        response = post(client, "auth.me", {})

        assert response.status_code == 200
        assert response.json() == {"user": {"id": user.id, "email": "ana@example.com", "role": "homeowner"}}

    def test_not_logged_in_returns_401(self, client):
        response = post(client, "auth.me", {})

        assert response.status_code == 401
        assert error_types(response) == ["not_authenticated"]

    def test_returns_401_after_logout(self, client, user):
        client.force_login(user)
        post(client, "auth.logout", {})

        response = post(client, "auth.me", {})

        assert response.status_code == 401
