import pytest


@pytest.fixture(autouse=True)
def fast_password_hasher(settings) -> None:
    # The real hasher is slow on purpose, which adds up over a test run.
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
