# SolarMatch

A marketplace where a homeowner describes a solar project once and installers compete for it with quotes.

The backend is Django with Django Ninja on Python 3.15, the database is PostgreSQL 17, and the frontend is Vue 3 with Vite, Vue Router and TypeScript, with TanStack Query for server data and TanStack Form with Zod schemas for the forms.

## Run

Needs Docker, with ports 5173, 8000 and 5433 free.

```sh
cp .env.example .env
docker compose up --build -d
docker compose exec server python manage.py seed
```

The secret key and the database credentials are read from `.env`, which is not in the repository; the example values work as they are. The app is at http://localhost:5173 and the API reference at http://localhost:8000/api/docs. The server applies migrations when it starts, and the seed can be run again safely.

## Demo logins

The seed creates three accounts, all with the password `solarmatch-demo`.

| Email | Role | Has |
|---|---|---|
| `homeowner@example.com` | Homeowner | Five projects, two of them with quotes |
| `installer@example.com` | Installer (Sunworks) | Three pending quotes |
| `installer2@example.com` | Installer (Brightside Solar) | Two pending quotes |

## Test

```sh
docker compose exec server python -m pytest
docker compose exec web npx vitest run
```

## Lint

```sh
docker compose exec server python -m ruff check
docker compose exec server python -m ruff format --check
docker compose exec server python -m mypy
docker compose exec web npm run lint
docker compose exec web npx vue-tsc -b
```

Ruff lints and checks formatting, mypy and `vue-tsc` check types, and `npm run lint` runs ESLint.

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

### Time spent / AI use

Since I was priorly unfamiliar with the entire stack, I was using AI as an assistant while building the app, but with understanding
of each part of the code. I was navigating the architectural and coding principals, questioning all the ambiguities around the
languages and frameworks.

I think I made it within one (and a half maybe) working day to accomplish everything, roughly 12h of work.


### Screenshots

Link to Google Drive with SC (public link): https://drive.google.com/drive/folders/1gPfied4JqljFMxzPiBmCIl8XlDYM_Y_j