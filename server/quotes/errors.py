class QuoteNotFoundError(Exception):
    """There is no such quote, or it is not the user's to see."""


class QuoteNotPendingError(Exception):
    """The quote was already accepted, declined or withdrawn."""


class QuoteChangedError(Exception):
    """The installer edited the quote after the homeowner last loaded it."""
