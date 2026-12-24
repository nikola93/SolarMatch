from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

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

    try:
        # In its own savepoint, so a refused insert does not break the caller's transaction.
        with transaction.atomic():
            return User.objects.create_user(email=email, password=password, role=role)
    except IntegrityError as e:
        # Two registrations with one email at the same moment both pass the check above.
        raise EmailTakenError from e
