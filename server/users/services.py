from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .errors import EmailTakenError, PasswordProblem, WeakPasswordError
from .models import User


def register_user(*, email: str, password: str, role: User.Role) -> User:
    email = User.objects.normalize_email(email)
    if User.objects.filter(email=email).exists():
        raise EmailTakenError

    try:
        validate_password(password, User(email=email))
    except ValidationError as e:
        problems = [PasswordProblem(str(err.code), err.messages[0]) for err in e.error_list]
        raise WeakPasswordError(problems) from e

    return User.objects.create_user(email=email, password=password, role=role)
