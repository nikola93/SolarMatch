import pytest
from django.db import IntegrityError

from .errors import EmailTakenError, WeakPasswordError
from .models import User
from .services import register_user

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery"


class TestUserManager:
    def test_create_user_lower_cases_the_email_and_hashes_the_password(self):
        user = User.objects.create_user(
            email=" Ana@Example.COM ", password=PASSWORD, role=User.Role.HOMEOWNER
        )

        assert user.email == "ana@example.com"
        assert user.password != PASSWORD
        assert user.check_password(PASSWORD)

    def test_create_user_requires_an_email(self):
        with pytest.raises(ValueError):
            User.objects.create_user(email="", password=PASSWORD)

    @pytest.mark.parametrize("role", ["", "admin"])
    def test_create_user_requires_a_valid_role(self, role):
        with pytest.raises(IntegrityError):
            User.objects.create_user(email="ana@example.com", password=PASSWORD, role=role)

    def test_every_role_is_accepted(self):
        for role in User.Role:
            User.objects.create_user(email=f"{role}@example.com", password=PASSWORD, role=role)

        assert User.objects.count() == len(User.Role)

    def test_get_by_natural_key_ignores_case(self):
        user = User.objects.create_user(email="ana@example.com", password=PASSWORD, role=User.Role.HOMEOWNER)

        assert User.objects.get_by_natural_key("ANA@example.com") == user


class TestRegisterUser:
    def test_creates_a_user_with_the_role(self):
        user = register_user(email="Ana@Example.com", password=PASSWORD, role=User.Role.HOMEOWNER)

        assert user.email == "ana@example.com"
        assert user.role == User.Role.HOMEOWNER
        assert user.check_password(PASSWORD)

    def test_taken_email_is_rejected(self):
        User.objects.create_user(email="ana@example.com", password=PASSWORD, role=User.Role.HOMEOWNER)

        with pytest.raises(EmailTakenError):
            register_user(email="ANA@example.com", password=PASSWORD, role=User.Role.INSTALLER)

    def test_weak_password_reports_every_problem(self):
        with pytest.raises(WeakPasswordError) as raised:
            register_user(email="ana@example.com", password="12345678", role=User.Role.HOMEOWNER)

        codes = [problem.code for problem in raised.value.problems]
        assert codes == ["password_too_common", "password_entirely_numeric"]
        assert not User.objects.exists()
