# Implementation Plan: Nutrition Tracker

**Branch**: `001-nutrition-tracker` | **Date**: 2026-11-26 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-nutrition-tracker/spec.md`

## Summary

A beginner-friendly nutrition tracker web app. Users sign in with email and password, set daily targets (calories, carbs, protein, fat, water) from their profile or edit them manually, log meals and water with automatic nutrition, see daily gauges in their local timezone, and review monthly, quarterly, and yearly history.

Technical approach: a Python 3.11+ Flask app with server-rendered Jinja2 pages, SQLite storage, and nutrition calculations in plain Python modules. Tailwind CSS is compiled with the standalone CLI and committed. Vanilla JavaScript handles small interactions. Starter dishes come from a bundled JSON file. Details are in [research.md](./research.md).

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.11+

**Primary Dependencies**: Flask (web layer, includes Jinja2 and Werkzeug); `tzdata` (Windows timezone names). Tests use pytest. Tailwind CSS is compiled with the standalone CLI (not a runtime dependency).

**Storage**: SQLite via the standard library `sqlite3` module; schema in [data-model.md](./data-model.md)

**Testing**: pytest for unit tests of calculations and validation, plus endpoint tests with the Flask test client

**Target Platform**: Modern desktop and mobile browsers, served by a local Flask server

**Project Type**: Web application (server-rendered pages plus a JSON API)

**Performance Goals**: Dashboard, log, and history pages respond within 1 second for one user with up to 1 year of entries

**Constraints**: No external food APIs; no ORM; no heavy frontend framework; all user data scoped by user ID; passwords stored as salted hashes; secrets from environment variables

**Scale/Scope**: Small scale (hundreds of users, a few entries per day each); about 15 starter dishes; 6 pages and about 25 endpoints

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | How the plan complies |
|-----------|--------|-----------------------|
| I. Simple, Clean Structure | Pass | Calculations live in `calculations.py`, separate from routes and storage. Flask and `tzdata` are the only runtime dependencies. Responsive CSS via Tailwind utilities. |
| II. Basic Validation | Pass | `validation.py` checks every request body and query at the route boundary. Errors name the field (see [contracts](./contracts/http-api.md)). |
| III. Essential Testing | Pass | Unit tests for targets, macros, and daily totals; endpoint tests for each main endpoint (success and invalid input); `pytest` runs everything. |
| IV. Basic Security and Data Isolation | Pass | Auth required on `/api/*` (except auth). Every query filters by `user_id`; other users' IDs return 404. Salted hashes; `SECRET_KEY` from env; parameterized SQL; Jinja2 auto-escaping. |
| Technology: Python 3.11+ | Pass | |
| Technology: one lightweight web framework | Pass | Flask, recorded in this plan and [research.md](./research.md) |
| Technology: sqlite3, no ORM | Pass | |
| Technology: pytest only test dependency | Pass | |
| Technology: secrets and DB files in `.gitignore` | Pass (task) | Add `*.db`, `.env`, and `.venv/` to `.gitignore` in the first task |

**Result**: All gates pass. No unjustified violations.

**Notes on user-requested tools**: The user's input asked for Vite, date-fns, Local Storage, Vanilla JS-only logic, and a JavaScript food dataset. These were replaced by the Python equivalents above because the user chose to keep the constitution (option A). Tailwind is kept as the styling tool, compiled without Node.js. Vanilla JS remains for interactions.

## Project Structure

### Documentation (this feature)

```text
specs/001-nutrition-tracker/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── http-api.md      # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
nutrition_tracker/
├── __init__.py          # create_app() factory; registers blueprints
├── config.py            # Reads SECRET_KEY and DB path from environment
├── db.py                # sqlite3 connection helpers and schema setup
├── validation.py        # Request validation; returns field-named errors
├── calculations.py      # Pure functions: maintenance calories, targets, macros, entry and daily totals, period summaries
├── dishes.py            # Starter dish loader; custom dish storage (archive on delete)
├── logs.py              # Meal and water log storage, scoped by user_id
├── auth.py              # Register, login, logout, delete account
├── routes_pages.py      # HTML page routes
├── routes_api.py        # JSON API routes
├── data/
│   └── starter_dishes.json
├── templates/           # Jinja2 pages (auto-escaped)
└── static/
    ├── css/app.css      # Compiled Tailwind output (committed)
    └── js/app.js        # Small vanilla JS helpers (timezone, forms, charts)

src/input.css            # Tailwind input file (@tailwind directives)
schema.sql               # Table definitions (see data-model.md)

tests/
├── conftest.py          # Temporary database and test client fixtures
├── test_calculations.py # Unit tests: targets, macros, totals, boundaries
├── test_validation.py   # Unit tests: invalid input messages
├── test_api_auth.py     # Auth endpoints and account deletion
├── test_api_dishes.py   # Dish endpoints and isolation
├── test_api_logs.py     # Meal and water endpoints and isolation
└── test_api_summary.py  # Daily and history summaries
```

**Structure Decision**: A single Flask package (`nutrition_tracker/`) with flat modules, one per responsibility. Business logic stays in `calculations.py`, away from routes and SQL (constitution I). Tests live in a top-level `tests/` folder and run with a single `pytest` command.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Extra runtime package `tzdata` | Windows needs it for IANA timezone names used by `zoneinfo` (FR-020) | Without it, local-timezone dashboards fail on Windows |
| Tailwind standalone CLI (build tool, not a dependency) | User asked for Tailwind styling | Plain CSS would avoid the tool, but the user chose Tailwind; no Node.js needed |
