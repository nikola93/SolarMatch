class ProjectNotFoundError(Exception):
    """There is no such project, or it is not the user's to see."""


class ZipCodeNotInStateError(Exception):
    """The ZIP code belongs to another state than the one given."""


class ProjectClosedError(Exception):
    """A quote on the project was accepted, so it takes no more quotes."""
