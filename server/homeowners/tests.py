import pytest
from django.contrib.auth import SESSION_KEY

from config.testing import error_types, post, url
from users.models import User

from .models import Homeowner

pytestmark = pytest.mark.django_db

VALID = {"email": "ana@example.com", "password": "correct-horse-battery"}


class TestHomeownerRegister:
    def test_creates_a_homeowner_and_logs_them_in(self, client):
        response = post(client, "homeowners.register", VALID)

        assert response.status_code == 200
        user = Homeowner.objects.get().user
        assert response.json() == {"user": {"id": user.id, "email": "ana@example.com", "role": "homeowner"}}
        assert user.role == User.Role.HOMEOWNER
        assert user.check_password(VALID["password"])
        assert client.session[SESSION_KEY] == str(user.id)

    def test_email_is_stored_lower_cased(self, client):
        post(client, "homeowners.register", VALID | {"email": "Ana@Example.COM"})

        assert User.objects.get().email == "ana@example.com"

    def test_taken_email_returns_400(self, client):
        post(client, "homeowners.register", VALID)

        response = post(client, "homeowners.register", VALID | {"email": "ANA@example.com"})

        assert response.status_code == 400
        assert error_types(response) == ["email_taken"]
        assert User.objects.count() == 1

    @pytest.mark.parametrize(
        "password, error_type",
        [
            ("short", "string_too_short"),
            ("password123", "password_too_common"),
            ("8291037465", "password_entirely_numeric"),
            ("ana@example.com", "password_too_similar"),
        ],
    )
    def test_weak_password_returns_400(self, client, password, error_type):
        response = post(client, "homeowners.register", VALID | {"password": password})

        assert response.status_code == 400
        assert error_types(response) == [error_type]
        assert not User.objects.exists()

    @pytest.mark.parametrize(
        "body, error_type",
        [
            ({"password": VALID["password"]}, "missing"),
            (VALID | {"email": "not-an-email"}, "value_error"),
            (VALID | {"x": 1}, "extra_forbidden"),
        ],
    )
    def test_invalid_request_returns_400(self, client, body, error_type):
        response = post(client, "homeowners.register", body)

        assert response.status_code == 400
        assert error_types(response) == [error_type]
        assert not User.objects.exists()

    def test_get_is_not_allowed(self, client):
        response = client.get(url("homeowners.register"))

        assert response.status_code == 405
