from typing import NamedTuple


class EmailTakenError(Exception):
    """Another user already has this email."""


class WrongRoleError(Exception):
    """The user's role is not allowed to do this."""


class PasswordProblem(NamedTuple):
    code: str
    message: str


class WeakPasswordError(Exception):
    """The password breaks one or more of the password rules."""

    def __init__(self, problems: list[PasswordProblem]) -> None:
        super().__init__(problems)
        self.problems = problems
