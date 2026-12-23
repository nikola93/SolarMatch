class InvalidCredentialsError(Exception):
    """The email and password do not belong to a user."""


class NotAuthenticatedError(Exception):
    """The request has no logged-in user."""
