# SolarMatch

A marketplace where a homeowner describes a solar project once and installers compete for it with quotes.

## Decisions

Choices made where the brief is silent or open.

### Data model

- An account has exactly one role, homeowner or installer, chosen at registration.
- A project is open until one of its quotes is accepted, then closed for good; it cannot be edited, deleted or reopened.
- A quote is pending, then accepted, declined or withdrawn, and none of those can be undone.
- The rules that must always hold, such as one accepted quote per project, are also database constraints.
- Prices and system sizes are decimals with two places and never pass through a float.

### API

- Every call is a POST to `/api/<role>/<resource>/<action>`, with ids in the body.
- Each role has its own endpoints, and the caller always comes from the session, never from the request.
- A project or quote that is not yours answers 404, the same as one that does not exist.
- Every error has the same shape: a list of entries with `type`, `loc` and `msg`.

### Login

- Email and password with a server-side session cookie and a CSRF token, not a JWT.
- Registering also logs you in.

### Pages

- Each role has its own pages, and opening the other role's page sends you home.
- Quotes are compared in one table with a column per quote, with the lowest price, lowest price per watt and longest warranty marked.
- Accepting and withdrawing ask for a second click, because neither can be undone.

### Who sees what

- Next to the ZIP code and state, an installer also sees the monthly bill, roof type and note, because a quote cannot be priced without them.
- A homeowner sees only the installer's company name, and no email address is shared in either direction.

### Edge cases

- A withdrawn quote disappears from the homeowner's comparison, while a declined one stays visible.
- If the installer edits a quote after the homeowner loaded it, accepting is refused until the homeowner has seen the new version.
- There is no limit on how many quotes an installer submits on one project.
- A warranty of 0 years is allowed.
- Price per watt is rounded half up, so 2.125 becomes 2.13.
- Sorting puts the lowest price or the longest warranty first.
- A ZIP code is five digits and must belong to the chosen state, which is one of the 50 states or DC.
- The average monthly bill is in whole dollars.
