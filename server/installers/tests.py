import pytest
from django.contrib.auth import SESSION_KEY

from config.testing import error_types, post, url
from users.models import User

from .models import Installer

pytestmark = pytest.mark.django_db

VALID = {"email": "office@example.com", "password": "correct-horse-battery", "company_name": "Sunworks"}


class TestInstallerRegister:
    def test_creates_an_installer_and_logs_them_in(self, client):
        response = post(client, "installers.register", VALID)

        assert response.status_code == 200
        installer = Installer.objects.get()
        user = installer.user
        assert response.json() == {
            "user": {"id": user.id, "email": "office@example.com", "role": "installer"}
        }
        assert installer.company_name == "Sunworks"
        assert user.role == User.Role.INSTALLER
        assert user.check_password(VALID["password"])
        assert client.session[SESSION_KEY] == str(user.id)

    def test_company_name_is_trimmed(self, client):
        post(client, "installers.register", VALID | {"company_name": "  Sunworks  "})

        assert Installer.objects.get().company_name == "Sunworks"

    def test_email_of_a_homeowner_is_taken(self, client):
        User.objects.create_user(email="office@example.com", password="x", role=User.Role.HOMEOWNER)

        response = post(client, "installers.register", VALID)

        assert response.status_code == 400
        assert error_types(response) == ["email_taken"]
        assert not Installer.objects.exists()

    @pytest.mark.parametrize(
        "body, error_type",
        [
            ({"email": VALID["email"], "password": VALID["password"]}, "missing"),
            (VALID | {"company_name": "   "}, "string_too_short"),
            (VALID | {"company_name": "x" * 201}, "string_too_long"),
            (VALID | {"password": "password123"}, "password_too_common"),
            (VALID | {"x": 1}, "extra_forbidden"),
        ],
    )
    def test_invalid_request_returns_400(self, client, body, error_type):
        response = post(client, "installers.register", body)

        assert response.status_code == 400
        assert error_types(response) == [error_type]
        assert not User.objects.exists()

    def test_user_is_not_kept_when_the_installer_cannot_be_created(self, client, monkeypatch):
        def fail(**kwargs):
            raise RuntimeError

        monkeypatch.setattr(Installer.objects, "create", fail)

        with pytest.raises(RuntimeError):
            post(client, "installers.register", VALID)

        assert not User.objects.exists()

    def test_get_is_not_allowed(self, client):
        response = client.get(url("installers.register"))

        assert response.status_code == 405
