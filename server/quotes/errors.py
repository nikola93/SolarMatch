class QuoteNotFoundError(Exception):
    """There is no such quote, or it is not the user's to see."""


class QuoteNotPendingError(Exception):
    """The quote was already accepted, declined or withdrawn."""
