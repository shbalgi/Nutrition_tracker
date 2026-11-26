# Research: Nutrition Tracker

**Feature**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

## 1. Language and runtime

- **Decision**: Python 3.11 or newer.
- **Rationale**: Required by the constitution (Technology Constraints). Matches the repo's existing `cpython-311` bytecode.
- **Alternatives considered**: Browser-only JavaScript with Local Storage. Rejected by the user during planning because it cannot meet sign-in and per-user isolation (FR-001, FR-002, FR-028).

## 2. Web framework

- **Decision**: Flask.
- **Rationale**: One small, widely documented framework. Ships with Jinja2 (auto-escaping, constitution IV), Werkzeug password hashing, signed session cookies, and a test client for pytest.
- **Alternatives considered**: FastAPI (adds Pydantic and an ASGI server; more concepts for beginners). Django (too large for this scope; brings its own ORM, which the constitution forbids without justification).

## 3. Storage

- **Decision**: `sqlite3` from the standard library, with parameterized queries only and a small schema file.
- **Rationale**: Constitution default; no ORM; zero extra dependencies; per-user data is simple to scope by `user_id`.
- **Alternatives considered**: SQLAlchemy (rejected: ORM not justified). JSON files (rejected: weak concurrency and isolation).

## 4. Authentication and passwords

- **Decision**: Email and password sign-in (clarified in the spec). Passwords hashed with `werkzeug.security.generate_password_hash` (salted, scrypt by default in current Werkzeug). Session via Flask's signed cookie. `SECRET_KEY` read from an environment variable.
- **Rationale**: Uses a library already installed with Flask, so no new dependency. Meets constitution IV.
- **Alternatives considered**: OAuth/social login (out of scope per clarification). Custom hashing (rejected: not "well-established").

## 5. Frontend

- **Decision**: Server-rendered HTML pages (Jinja2 templates) with semantic markup, vanilla JavaScript for small interactions (form helpers, timezone detection, chart rendering from JSON), and Tailwind CSS compiled to a static stylesheet using the **Tailwind standalone CLI** (a single binary, no Node.js or npm). The compiled CSS file is committed.
- **Rationale**: Keeps the runtime Python-only, satisfies the user's Tailwind choice and the constitution's "no heavy frontend framework" rule, and keeps the build a one-off step.
- **Alternatives considered**: Tailwind via CDN script (adds a runtime third-party dependency and needs internet). Full Vite + npm toolchain (adds Node tooling that the constitution does not allow by default). Plain CSS only (simpler, but the user asked for Tailwind).

## 6. Timezone handling

- **Decision**: Use the standard library `zoneinfo`. The browser reports its IANA timezone name (from `Intl.DateTimeFormat().resolvedOptions().timeZone`). The server validates it and uses it to compute the local "today" and the day boundaries. Logged times are stored in UTC with the local date as a separate column.
- **Rationale**: Meets FR-020 and the spec's "user's local timezone" requirement without a date library. On Windows, `zoneinfo` needs the `tzdata` package, so `tzdata` is the only extra dependency and is justified by that need.
- **Alternatives considered**: date-fns (JavaScript; not used because the backend is Python). `pytz` (older, not needed with `zoneinfo`).

## 7. Charts and gauges

- **Decision**: Gauges and history bars are CSS-based (`<progress>`-style bars and CSS width/conic-gradient) rendered by the server, with a small vanilla JS helper where needed. No chart library.
- **Rationale**: The required visuals are simple progress comparisons and bar summaries. A chart library would add a dependency for little benefit.
- **Alternatives considered**: Chart.js (adds a third-party JS dependency). SVG generated in Python (more code for the same result).

## 8. Starter dish data

- **Decision**: A JSON file, `data/starter_dishes.json`, with at least 15 preconfigured dishes. Each dish has one measurement basis (gram, cup, or piece) and per-unit carbs, protein, and fat. Loaded once at startup and read-only.
- **Rationale**: Simple, no external APIs, easy to edit by hand (spec assumption: no external food database).
- **Alternatives considered**: A database table seeded at startup (more moving parts for read-only data). An external food API (out of scope).

## 9. Calculation defaults (documented assumptions)

These fill gaps the spec leaves open. They are defaults the user can override by editing targets (FR-004).

- **Maintenance calories**: Mifflin-St Jeor equation. Convert pounds to kg (÷ 2.20462) and inches to cm (× 2.54). Male: 10·kg + 6.25·cm − 5·age + 5. Female: 10·kg + 6.25·cm − 5·age − 161. Multiply by an activity factor of 1.2 (sedentary, since the spec has no activity input).
- **Goal adjustment**: lose = maintenance − 500 kcal; maintain = maintenance; gain = maintenance + 500 kcal (FR-003, clarified).
- **Calorie-to-macro conversion**: 4 kcal per gram carbs, 4 kcal per gram protein, 9 kcal per gram fat (spec assumption).
- **Macro split (by calories)**:
  - lose: 35% protein, 35% carbs, 30% fat
  - maintain: 30% protein, 40% carbs, 30% fat
  - gain: 25% protein, 45% carbs, 30% fat
  - Grams = calories × share ÷ kcal-per-gram, rounded to whole grams.
- **Water target**: 35 ml per kg of body weight, rounded to the nearest 50 ml. Water is stored and shown in milliliters (spec assumption).
- **Plausible ranges** (FR-005, FR-005a): weight 50–1000 lb, height 20–108 in, age 13–120, sex from {female, male}.
- **Calories check**: values below 1000 kcal are allowed but a warning message is shown (not blocking), so users with unusual needs are not blocked.

## 10. Testing

- **Decision**: pytest for unit tests (calculations, validation) and endpoint tests with the Flask test client against a temporary SQLite database.
- **Rationale**: Constitution III; no external services needed; single `pytest` command.
- **Alternatives considered**: Selenium/Playwright browser tests (heavier; out of scope for basic tests).
