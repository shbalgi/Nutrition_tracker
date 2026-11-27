# Nutrition Tracker

A lightweight, beginner-friendly nutrition tracker web app built with Python and Flask. Sign in, set daily targets for calories, carbs, protein, fat, and water, log meals and water through the day, and check your progress on a dashboard and in monthly, quarterly, and yearly history charts.

## Features

- **Accounts:** register and sign in. Each user can only see and change their own data.
- **Targets:** calculated from your weight, height, and goal (lose, maintain, or gain weight). You can edit them at any time.
- **Dishes:** a starter list (including Indian dishes) plus your own custom dishes, measured in grams, cups, or pieces.
- **Daily log:** add, edit, or delete meal and water entries. Nutrition is calculated automatically.
- **Today dashboard:** gauges comparing what you have consumed with your targets, using your local timezone.
- **History:** Monthly, Quarterly, and Yearly charts. Each nutrient has its own graph with the target and actual values for each day. Past days keep the target that applied on that day.

## Tech stack

- Python 3 and Flask, with SQLite for storage (no external database server).
- Server-rendered HTML templates with plain JavaScript for interactions and SVG charts.
- Tailwind CSS (compiled into `nutrition_tracker/static/css/app.css`).
- pytest for tests.

## Getting started

### Prerequisites

- Python 3 (the app was tested with Python 3.14).

### Install

```powershell
cd <project-folder>
python -m pip install -r requirements.txt -r requirements-dev.txt
```

### Run the app

`SECRET_KEY` is required outside tests. Use a long random string.

PowerShell (Windows):

```powershell
$env:SECRET_KEY = "replace-with-a-long-random-string"
$env:FLASK_APP = "nutrition_tracker"
python -m flask run --port 5055
```

Bash (macOS or Linux):

```bash
export SECRET_KEY="replace-with-a-long-random-string"
export FLASK_APP=nutrition_tracker
python -m flask run --port 5055
```

Open <http://127.0.0.1:5055>, then choose **Create an account** on the sign-in page.

Notes:

- Set the variables in the same terminal that runs the server.
- Use `python -m flask`, because `flask` may not be on the PATH on Windows.
- The database is created at `instance/nutrition.db`. Set `NUTRITION_DB_PATH` to use another file.
- Restart the server after changing Python, template, or JavaScript files.

### Run the tests

```powershell
python -m pytest -q
```

## Project structure

```text
nutrition_tracker/          Flask application
  __init__.py               App factory and CSRF guard
  config.py, db.py          Settings and SQLite connection
  routes_pages.py           HTML pages (/, /log, /dishes, /targets, /history, /account, /login, /register)
  routes_api.py             JSON API used by the pages
  calculations.py           Target and nutrition calculations (pure functions)
  targets.py, logs.py, dishes.py, auth.py   Business logic
  validation.py             Input validation with clear error messages
  templates/                Jinja2 HTML templates
  static/                   CSS and JavaScript
schema.sql                  Database schema
src/input.css               Tailwind source styles
tests/                      pytest unit and API tests
specs/001-nutrition-tracker Specification, plan, data model, API contract, and tasks
docs/                       Clarification log, review record, validation plan, and prompt log
screenshots/                Screenshots of the app pages and verification output
.specify/                   Spec Kit project constitution and templates
```

Start with `specs/001-nutrition-tracker/spec.md` to see the requirements, and `.specify/memory/constitution.md` for the project principles. The documents in `docs/` record the clarification answers, the review of the specification, the validation cases with expected outcomes, and the prompts used during development.

## Security

- Passwords are hashed. Sign-in is required for all data pages and API calls.
- Every query is scoped to the signed-in user.
- State-changing API requests must send `Content-Type: application/json`.
- Keep `SECRET_KEY` out of source control. Do not commit `instance/` or `.env` files (see `.gitignore`).

## Nutrition data

Starter dish values are reference estimates, not medical advice. Verify values against a trusted source before relying on them.
