# Tasks: Nutrition Tracker

**Input**: Design documents from `/specs/001-nutrition-tracker/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/http-api.md, quickstart.md

**Tests**: Included. Constitution Principle III requires pytest unit tests for core calculations and basic endpoint tests, so test tasks appear in each story phase. Each test task is written before its implementation task in the same phase.

**Organization**: Tasks are grouped by user story (US1 to US5 from spec.md, in priority order) so each story can be built and tested on its own.

**Field citations**: Constrained fields cite `data-model.md` as `(data-model.md: Entity.field)`. Entity names match the headings in data-model.md (User, Daily Targets, Custom Dish, Starter Dish, Meal Entry, Water Log).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: User story label (US1 to US5). Setup, Foundational, and Polish tasks have no label.
- Every description names an exact file path.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project layout, dependency files, and the stylesheet build

- [X] T001 [P] Create `requirements.txt` at the repository root with `flask` and `tzdata`, and `requirements-dev.txt` with `pytest` (plan.md Technical Context)
- [X] T002 [P] Create `.gitignore` at the repository root with `*.db`, `.env`, `.venv/`, `__pycache__/`, and `.pytest_cache/` (plan.md Constitution Check, Principle IV)
- [X] T003 Create the folder layout `nutrition_tracker/templates/`, `nutrition_tracker/templates/partials/`, `nutrition_tracker/static/css/`, `nutrition_tracker/static/js/`, `nutrition_tracker/data/`, `src/`, and `tests/` (plan.md Project Structure)
- [X] T004 [P] Create `src/input.css` with the Tailwind `@tailwind` directives and compile it with the Tailwind standalone CLI to `nutrition_tracker/static/css/app.css`, scanning `nutrition_tracker/templates/**/*.html` and `nutrition_tracker/static/js/*.js`; commit the compiled output (research.md section 5)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core app, database, validation, and sign-in. Every user story depends on these.

**CRITICAL**: No user story work can begin until this phase is complete.

- [X] T005 Create `nutrition_tracker/config.py` that reads `SECRET_KEY` (required outside tests) and `NUTRITION_DB_PATH` (default `instance/nutrition.db`) from environment variables, with no secrets in code (plan.md Source Code, Principle IV)
- [X] T006 [P] Create `schema.sql` at the repository root with tables `users`, `targets`, `custom_dishes`, `meal_entries`, and `water_logs`, the indexes listed in data-model.md, and CHECK constraints for each constrained field: (data-model.md: User.email, User.password_hash, User.sex, User.age, User.weight_lb, User.height_in, User.goal, Daily Targets.calories_kcal, Daily Targets.carbs_g, Daily Targets.protein_g, Daily Targets.fat_g, Daily Targets.water_ml, Daily Targets.source, Custom Dish.name, Custom Dish.basis, Custom Dish.carbs_per_unit, Custom Dish.protein_per_unit, Custom Dish.fat_per_unit, Custom Dish.archived, Meal Entry.quantity, Meal Entry.basis, Water Log.amount_ml). Use `ON DELETE CASCADE` from each child table to `users.id`.
- [X] T007 Create `nutrition_tracker/db.py` with `get_db()` (per-request `sqlite3` connection, `Row` factory, `PRAGMA foreign_keys = ON`), `close_db()`, and `init_db()` that runs `schema.sql` (depends on T005, T006)
- [X] T008 [P] Create `nutrition_tracker/validation.py` with `ValidationError(field, message)`, helpers `required_text`, `parse_number`, `parse_int`, `parse_choice`, and `parse_timezone` (IANA name via `zoneinfo`, error field `timezone`), plus `error_response(err)` returning `{"error": ..., "field": ...}`. Messages are plain language and never include internals (FR-027).
- [X] T009 Create `nutrition_tracker/__init__.py` with `create_app()`: loads config, sets session cookies to HttpOnly and SameSite=Lax, calls `init_db()`, registers `close_db`, registers JSON handlers for `ValidationError`, 401, and 404, and registers the blueprints. Also create `nutrition_tracker/routes_pages.py` and `nutrition_tracker/routes_api.py` with empty `Blueprint` objects (depends on T005, T007, T008)
- [X] T010 Create `nutrition_tracker/auth.py` with `hash_password` and `verify_password` using `werkzeug.security` (salted hashes only; data-model.md: User.password_hash), `sign_in(user_id)`, `sign_out()`, `current_user_id()`, and a `login_required` decorator that returns 401 JSON for `/api/*` and redirects to `/login` for pages (depends on T007, T009)
- [X] T011 [P] Create `tests/conftest.py` with fixtures for a temporary database (via `NUTRITION_DB_PATH`), an app in testing mode, a Flask test `client`, and a `make_user(client, **overrides)` helper that registers and signs in (depends on T009)
- [X] T012 [P] Create `nutrition_tracker/templates/base.html` with a semantic layout (`header`, `nav`, `main`, `footer`), the compiled `css/app.css` link, a responsive container, and a block for page content (depends on T004, T009)
- [X] T013 [P] Create `nutrition_tracker/static/js/app.js` with vanilla helpers: `fetchJson(url, options)` that sends and parses JSON and surfaces the `error` text on failure, `browserTimezone()` returning `Intl.DateTimeFormat().resolvedOptions().timeZone`, and a form-submit helper that shows field errors next to inputs (research.md section 6)
- [X] T014 Add `validate_email` (lowercase, max 254 characters, basic format; data-model.md: User.email) and `validate_password` (minimum 8 characters, contracts/http-api.md Auth) to `nutrition_tracker/validation.py`. Then implement `POST /api/auth/login` and `POST /api/auth/logout` in `nutrition_tracker/routes_api.py`. Login returns the same message for a wrong email or password (contracts/http-api.md Auth). Logout returns 204 (depends on T008, T010)
- [X] T015 Create `GET /login` in `nutrition_tracker/routes_pages.py` with `nutrition_tracker/templates/login.html`: a labeled email and password form that calls `/api/auth/login` through `app.js` and redirects to `/` on success (depends on T012, T013, T014)

**Checkpoint**: The app starts, a user can sign in through the API and `/login`, and unauthenticated API calls return 401.

---

## Phase 3: User Story 1 - Set Up Daily Targets (Priority: P1) MVP

**Goal**: A new user registers with age, sex, weight, height, and goal. The app calculates daily Calories, Carbs, Protein, Fats, and Water targets. The user can edit any target, and profile changes ask before replacing manual values.

**Independent Test**: Register with known inputs and check the targets against the documented rules. Edit Protein and confirm the new value is kept. Change weight and confirm the app asks before it replaces manual values.

### Tests for User Story 1

- [X] T016 [P] [US1] Create target tests in `tests/test_calculations.py`: Mifflin-St Jeor maintenance for one known male and one known female profile, lose and gain adjustments of exactly ±500 kcal, macro grams for each goal, and water rounding to the nearest 50 ml (research.md section 9)
- [X] T017 [P] [US1] Create profile validation tests in `tests/test_validation.py`: weight 0, negative height, non-numeric weight, empty values, age 12 and 121, and sex or goal outside the allowed options. Each error names its field (data-model.md: User.weight_lb, User.height_in, User.age, User.sex, User.goal).
- [X] T018 [P] [US1] Create registration tests in `tests/test_api_auth.py`: successful registration creates calculated targets and signs in; weight `abc` returns 400 naming `weight_lb` and creates no account; a duplicate email returns 409; a password under 8 characters returns 400 naming `password`; login failure returns the same message for a wrong email and a wrong password

### Implementation for User Story 1

- [X] T019 [US1] Create `nutrition_tracker/calculations.py` with pure functions `maintenance_calories(sex, age, weight_lb, height_in)` (Mifflin-St Jeor × 1.2, with pounds converted to kg and inches to cm), `calorie_target(maintenance, goal)` (lose −500, gain +500, maintain unchanged), `macro_targets(calories, goal)` (split 35/35/30 for lose, 30/40/30 for maintain, and 25/45/30 for gain (protein/carbs/fat at 4/4/9 kcal per gram, rounded to whole grams)), and `water_target_ml(weight_lb)` (35 ml per kg, rounded to 50 ml), plus `calculate_targets(profile)`. Every output is non-negative (data-model.md: Daily Targets.calories_kcal, Daily Targets.carbs_g, Daily Targets.protein_g, Daily Targets.fat_g, Daily Targets.water_ml). Use the tests from T016 as the spec.
- [X] T020 [US1] Add `validate_profile(data)` to `nutrition_tracker/validation.py`: `sex` is `female` or `male` (data-model.md: User.sex); `age` is an integer from 13 to 120 (User.age); `weight_lb` is 50 to 1000 (User.weight_lb); `height_in` is 20 to 108 (User.height_in); `goal` is `lose`, `maintain`, or `gain` (User.goal); `timezone` is a valid IANA name (User.timezone). Each error names its field.
- [X] T021 [US1] Implement `POST /api/auth/register` in `nutrition_tracker/routes_api.py`: validate with `validate_email`, `validate_password`, and `validate_profile`; store the lowercased email (data-model.md: User.email, unique, duplicate returns 409) and the salted hash (User.password_hash); insert the user's profile (including `User.timezone`, set from the browser's zone if the form leaves it blank) and a `targets` row with `source` = `calculated` (Daily Targets.source) in one transaction; sign in; return 201.
- [X] T022 [US1] Create `nutrition_tracker/targets.py` with `get_targets(user_id)`, `save_manual_targets(user_id, fields)` (each value ≥ 0, sets `source` to `manual`; data-model.md: Daily Targets.calories_kcal, Daily Targets.carbs_g, Daily Targets.protein_g, Daily Targets.fat_g, Daily Targets.water_ml), and `recalculate_targets(user_id)` (sets `source` to `calculated`). Every query filters by `user_id`.
- [X] T023 [US1] Implement `GET /api/targets`, `PUT /api/targets` (any subset of the five fields; a validation failure names the field and keeps the previous values, FR-006), and `POST /api/targets/recalculate` in `nutrition_tracker/routes_api.py` (contracts/http-api.md Targets)
- [X] T024 [US1] Implement `PUT /api/profile` in `nutrition_tracker/routes_api.py` using `validate_profile`, which also validates `timezone`. If no target is manual, recalculate. If any target is manual, keep the targets and return `needs_confirmation: true` (contracts/http-api.md Targets; FR-004; User.age, User.sex, User.weight_lb, User.height_in, User.goal).
- [X] T025 [US1] Create `GET /register` in `nutrition_tracker/routes_pages.py` with `nutrition_tracker/templates/register.html`: labeled email, password, sex (select), age, weight_lb, height_in, goal (select), and timezone (select, defaulting to `browserTimezone()`) fields. Use `inputmode` where it helps. Show per-field errors, and submit to `/api/auth/register` through `app.js` (data-model.md: User.age, User.weight_lb, User.height_in, User.sex, User.goal).
- [X] T026 [US1] Create `GET /targets` in `nutrition_tracker/routes_pages.py` with `nutrition_tracker/templates/targets.html`: the five targets and a "calculated" or "manual" label, an edit form for the five fields, a Recalculate button, a profile form for age, sex, weight, height, goal, and timezone, and a confirmation prompt when `needs_confirmation` is true.
- [X] T027 [US1] Create `tests/test_api_targets.py`: GET returns five targets after registration; PUT changes Protein and sets `source` to `manual`; PUT with a negative value returns 400 naming the field and keeps the old values; PUT profile with manual targets returns `needs_confirmation: true`; recalculate restores calculated values; another user's session cannot see these targets (data-model.md: Daily Targets.source)

**Checkpoint**: User Story 1 works on its own. A user can register, see targets, edit them, and handle profile changes.

---

## Phase 4: User Story 2 - Manage Dishes (Priority: P2)

**Goal**: Users browse 15 or more starter dishes, add custom dishes, edit them, and archive them.

**Independent Test**: Open the dish list, confirm the starter dishes are present, add a custom dish, edit it, delete it, and confirm the list changes.

### Tests for User Story 2

- [X] T028 [P] [US2] Create `tests/test_api_dishes.py`: the list includes at least 15 starter dishes, each with a basis; adding "Oatmeal" (cup, 27 g carbs, 5 g protein, 3 g fat) returns 201 and appears in the list; editing protein saves; delete archives the dish and hides it from the list; PUT on a starter dish returns 404; a duplicate active name returns 409; negative carbs return 400 naming `carbs_per_unit`; another user's dish returns 404 (data-model.md: Custom Dish.name, Custom Dish.archived)
- [X] T029 [US2] Add dish validation tests to `tests/test_validation.py`: empty name, a name over 80 characters, a basis outside gram, cup, and piece, and a nutrient below 0 or above 1000. Each error names its field (data-model.md: Custom Dish.name, Custom Dish.basis, Custom Dish.carbs_per_unit, Custom Dish.protein_per_unit, Custom Dish.fat_per_unit).

### Implementation for User Story 2

- [X] T030 [P] [US2] Create `nutrition_tracker/data/starter_dishes.json` with at least 15 dishes. Each has `id` (for example `starter-oatmeal`), `name`, `basis` (`gram`, `cup`, or `piece`), `carbs_per_unit`, `protein_per_unit`, and `fat_per_unit` (data-model.md: Starter Dish.id, Starter Dish.name, Starter Dish.basis, Starter Dish.carbs_per_unit, Starter Dish.protein_per_unit, Starter Dish.fat_per_unit). Include a "Boiled Egg" piece dish with 1 g carbs, 6 g protein, and 5 g fat per piece (spec US3).
- [X] T031 [US2] Add `validate_dish(data)` to `nutrition_tracker/validation.py`: name is 1 to 80 characters (data-model.md: Custom Dish.name); basis is `gram`, `cup`, or `piece` (Custom Dish.basis); each nutrient is a number from 0 to 1000 (Custom Dish.carbs_per_unit, Custom Dish.protein_per_unit, Custom Dish.fat_per_unit). Each error names its field.
- [X] T032 [US2] Create `nutrition_tracker/dishes.py` with `load_starter_dishes()` (reads and validates `starter_dishes.json` once, Starter Dish fields), `list_dishes(user_id)` (starter dishes plus the user's non-archived custom dishes), `create_custom_dish`, `update_custom_dish` (custom dishes only), and `archive_custom_dish` (sets `archived` to 1, Custom Dish.archived). Names are unique per user among active dishes (Custom Dish.name) and return 409 on conflict.
- [X] T033 [US2] Implement `GET /api/dishes`, `POST /api/dishes` (201), `PUT /api/dishes/{id}` (starter returns 404), and `DELETE /api/dishes/{id}` (204, archives) in `nutrition_tracker/routes_api.py` (contracts/http-api.md Dishes; Custom Dish.name, Custom Dish.basis, Custom Dish.carbs_per_unit, Custom Dish.protein_per_unit, Custom Dish.fat_per_unit)
- [X] T034 [US2] Create `GET /dishes` in `nutrition_tracker/routes_pages.py` with `nutrition_tracker/templates/dishes.html`: a semantic list or table of starter and custom dishes showing name, basis, and per-unit values; an add and edit form with per-field errors; and an archive button for custom dishes

**Checkpoint**: User Story 2 works on its own. Dishes can be listed, added, edited, and archived.

---

## Phase 5: User Story 3 - Log Meals and Water Throughout the Day (Priority: P3)

**Goal**: Users add, edit, and delete meal entries and water logs several times a day. Nutrition is calculated automatically and totals update right away.

**Independent Test**: Log three meals and two water entries for today, edit one meal quantity, delete one water entry, and verify the day's totals.

### Tests for User Story 3

- [X] T035 [US3] Add entry nutrition tests to `tests/test_calculations.py`: 2 pieces of Boiled Egg (1 g carbs, 6 g protein, 5 g fat per piece) gives 12 g protein and 146 kcal (4×2 + 4×12 + 9×10); 0.5 cup works; the 4/4/9 kcal rule holds (FR-014)
- [X] T036 [P] [US3] Create `tests/test_api_logs.py`: POST meal returns 201 with server-computed nutrition (Meal Entry.calories_kcal, Meal Entry.carbs_g, Meal Entry.protein_g, Meal Entry.fat_g); a basis that differs from the dish returns 400 naming `basis`; quantity 0, blank, or fractional pieces return 400 naming `quantity`; editing quantity recalculates; deleting removes the entry; two water logs of 250 ml total 500 ml; amount 0 returns 400 naming `amount_ml`; another user's meal returns 404 on PUT and DELETE (data-model.md: Meal Entry.quantity, Meal Entry.basis, Water Log.amount_ml)

### Implementation for User Story 3

- [X] T037 [US3] Add `entry_nutrition(per_unit, basis, quantity)` to `nutrition_tracker/calculations.py`, returning `calories_kcal`, `carbs_g`, `protein_g`, and `fat_g` (data-model.md: Meal Entry.calories_kcal, Meal Entry.carbs_g, Meal Entry.protein_g, Meal Entry.fat_g) with calories = 4 × carbs + 4 × protein + 9 × fat (FR-013, FR-014). Also add `local_date_for(tz_name, now_utc)` using `zoneinfo`, which returns the local `YYYY-MM-DD` (FR-019). Also add `local_date_for(tz_name, now_utc)` using `zoneinfo`, which returns the local `YYYY-MM-DD` (FR-019).
- [X] T038 [US3] Add `validate_meal(data, dish)` and `validate_water(data)` to `nutrition_tracker/validation.py`: `dish_ref` is `starter:<id>` or `custom:<id>`; `basis` equals the dish's single basis (data-model.md: Meal Entry.basis); `quantity` is greater than 0 and at most 10000, and is a whole number for `piece` (Meal Entry.quantity); `amount_ml` is greater than 0 and at most 5000 (Water Log.amount_ml) and names `amount_ml`.
- [X] T039 [US3] Create `nutrition_tracker/logs.py` with meal create (resolves the dish, snapshots `dish_name` and nutrition, sets `local_date` from the profile timezone and `logged_at` in UTC; data-model.md: Meal Entry.local_date, Meal Entry.dish_ref, Meal Entry.dish_name, Meal Entry.logged_at, Meal Entry.calories_kcal, Meal Entry.carbs_g, Meal Entry.protein_g, Meal Entry.fat_g, Water Log.logged_at, meal update (recalculates from the stored per-unit values, which are the snapshot divided by the old quantity, so later dish edits do not change past entries, FR-010), meal delete, and the same operations for water logs (Water Log.local_date, Water Log.amount_ml). Every query filters by `user_id`.
- [X] T040 [US3] Implement `GET`, `POST`, `PUT`, and `DELETE` for `/api/meals` and `/api/water` in `nutrition_tracker/routes_api.py`. `POST` uses the user's profile timezone for `local_date` and does not take `tz`. `GET` accepts `date`. Other users' IDs return 404 (contracts/http-api.md Meal entries, Water logs).
- [X] T041 [US3] Create `GET /log` in `nutrition_tracker/routes_pages.py` with `nutrition_tracker/templates/log.html`: date navigation with `?date=`, a meal list with each entry's nutrition, an add form (dish picker from `/api/dishes`, quantity, and the dish's basis shown), a water list and add form, edit and delete controls, and a daily totals region
- [X] T042 [US3] Add form handlers to `nutrition_tracker/static/js/app.js` for meal and water add, edit, and delete. After each change, re-render the list and totals without a page reload (FR-017).

**Checkpoint**: User Story 3 works on its own. Meals and water can be logged, edited, and deleted, with correct per-entry nutrition.

---

## Phase 6: User Story 4 - View Today's Gauge Dashboard (Priority: P4)

**Goal**: The dashboard shows gauges for Calories, Carbs, Protein, Fats, and Water. "Today" follows the user's local timezone.

**Independent Test**: Set known targets, log known amounts, and check each gauge's percentage and state.

### Tests for User Story 4

- [X] T043 [US4] Add gauge and total tests to `tests/test_calculations.py`: Protein at 60 of 100 g shows 60%; Calories at 2300 of 2000 shows 115% with `over_target`, with no cap; zero consumed shows 0%; a target of 0 or missing shows `no_target`; `daily_totals` sums meal entries and water (FR-018 to FR-021)
- [X] T044 [P] [US4] Create the daily summary tests in `tests/test_api_summary.py`: GET `/api/summary/daily` returns all five gauges; no entries gives zeros; a meal logged at 23:30 in `Asia/Kolkata` counts toward that local date and not the UTC date (FR-019); the profile timezone decides the local date (Meal Entry.local_date, Water Log.local_date); an unauthenticated GET `/api/summary/daily` returns 401 (FR-019; Constitution IV)

### Implementation for User Story 4

- [X] T045 [US4] Add `daily_totals(entries, water_logs)` and `gauge(consumed, target)` to `nutrition_tracker/calculations.py`. `gauge` returns a percentage that is not capped, an `over_target` flag above 100%, and `no_target` when the target is 0 or missing (FR-020, FR-021; data-model.md: Daily Targets.calories_kcal)
- [X] T046 [US4] Add `daily_summary(user_id, local_date)` to `nutrition_tracker/logs.py`. It sums the user's meal entries and water logs for that local date (Meal Entry.local_date, Water Log.local_date), loads targets, and returns the five gauges.
- [X] T047 [US4] Implement `GET /api/summary/daily` in `nutrition_tracker/routes_api.py`. `date` defaults to the local today in the profile timezone. (contracts/http-api.md Summaries).
- [X] T048 [US4] Create `GET /` in `nutrition_tracker/routes_pages.py` with `nutrition_tracker/templates/dashboard.html` and `nutrition_tracker/templates/partials/gauge.html`. Each gauge shows consumed, target, and percentage, with an over-target label and a "no target set" state. Use `role="progressbar"` with ARIA values, and a responsive grid.
- [X] T049 [US4] Update `nutrition_tracker/static/js/app.js` so the dashboard refetches `/api/summary/daily` after any meal or water change to update gauges without a reload (SC-003)

**Checkpoint**: User Story 4 works on its own. Gauges show correct values in the user's local timezone.

---

## Phase 7: User Story 5 - View Monthly, Quarterly, and Yearly History (Priority: P5)

**Goal**: Users view history charts for Monthly, Quarterly, and Yearly periods, with an empty state for periods without data.

**Independent Test**: Seed several days across two months and check each period view.

### Tests for User Story 5

- [X] T050 [US5] Add history unit tests to `tests/test_calculations.py`: `history_days` gives one entry per calendar day, zero for unlogged past days, and `null` after today (FR-023 to FR-025)
- [X] T051 [US5] Add history API tests to `tests/test_api_logs.py`: the quarter response has one day per calendar day with the current targets, and an unknown `period` returns 400 naming `period` (contracts/http-api.md Summaries)

### Implementation for User Story 5

- [X] T052 [US5] Add `period_bounds(period, end_date)` (month, calendar quarter, or calendar year containing `end_date`) and `history_days(start, end, today, daily_rows)` to `nutrition_tracker/calculations.py`. It returns one entry per calendar day: unlogged past days are 0, and days after today are `None`.
- [X] T053 [US5] `history_summary(user_id, period, end_date)` to `nutrition_tracker/logs.py`. It groups the user's meal entries and water logs by `local_date` within the period bounds, using the profile timezone (Meal Entry.local_date, Water Log.local_date), and returns `targets`, `days`, and an `empty` flag.
- [X] T054 [US5] Implement `GET /api/summary/history` in `nutrition_tracker/routes_api.py`. `period` must be `month`, `quarter`, or `year` (400 naming `period` otherwise). `end_date` defaults to the local today in the profile timezone. (contracts/http-api.md Summaries).
- [X] T055 [US5] Create `GET /history` in `nutrition_tracker/routes_pages.py` with `nutrition_tracker/templates/history.html`: Monthly, Quarterly, and Yearly period selectors. `pages.js` draws five SVG graphs (Calories, Carbs, Protein, Fat, Water), each with a target and an actual shaded line per day on the same axes, plus a legend, with no chart library. An empty-state message replaces the graphs for periods without data (FR-024, FR-025).
- [X] T055a [US5] Add `target_snapshots` table to `schema.sql` (user_id, effective_date as YYYY-MM-DD, five target columns, primary key on user_id and effective_date). Add `record_snapshot`, `target_snapshots`, and a baseline snapshot for legacy accounts to `nutrition_tracker/targets.py`. Record a snapshot on registration and whenever targets are saved or recalculated (FR-029).
- [X] T055b [US5] Change `target_on(day, snapshots, fallback)` and `history_days` in `nutrition_tracker/calculations.py`, and `history_summary` in `nutrition_tracker/logs.py`, so each day carries the target in effect on that day (FR-029).
- [X] T055c [US5] Add tests: `test_target_on_uses_the_snapshot_in_effect_that_day` in `tests/test_calculations.py`, and `test_past_days_keep_the_target_that_was_in_effect_then` in `tests/test_api_logs.py` (a later target change does not change an earlier day) (FR-029).

**Checkpoint**: User Story 5 works on its own. All five stories are functional.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Account deletion (FR-028), security checks, responsive review, and final validation

- [X] T056 Implement `DELETE /api/account` in `nutrition_tracker/routes_api.py`. It requires the correct password (data-model.md: User.password_hash), deletes the user row so `ON DELETE CASCADE` removes targets, custom dishes, meal entries, and water logs, clears the session, and returns 204 (FR-028).
- [X] T057 Create `GET /account` in `nutrition_tracker/routes_pages.py` with `nutrition_tracker/templates/account.html`: a delete-account form that asks for the password and a clear confirmation
- [X] T058 Add account deletion tests to `tests/test_api_auth.py`: the wrong password is rejected and nothing is deleted; the correct password removes the user and all child rows; the session is cleared; login fails afterward; other users' data is unchanged
- [X] T059 Security hardening in `nutrition_tracker/routes_api.py` and `nutrition_tracker/__init__.py`: reject state-changing `/api/*` requests that are not `application/json` (CSRF protection without a new dependency; add a test that a form-encoded POST is rejected); confirm error responses never include tracebacks or SQL (FR-027); confirm `SECRET_KEY` is read only from the environment (Principle IV)
- [X] T060 [P] Responsive and semantic pass over `nutrition_tracker/templates/*.html` and `nutrition_tracker/templates/partials/*.html`: check Tailwind breakpoints for phone and desktop widths (FR-026), labels for every input, and landmark elements
- [X] T061 [P] Update `specs/001-nutrition-tracker/quickstart.md` setup commands to `pip install -r requirements.txt -r requirements-dev.txt` and add the Tailwind build command from T004
- [X] T062 Run `pytest` and confirm all tests pass. Then walk through the 12 scenarios in `specs/001-nutrition-tracker/quickstart.md` and record any mismatch.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup. Blocks all user stories.
- **User Stories (Phase 3 to 7)**: Each depends on Foundational. US1 must finish first because it creates the registration and profile flow that the other stories use in manual testing. US2 can follow US1. US3 depends on US2 (dishes). US4 depends on US3 (logs). US5 depends on US3 and US4 (summaries).
- **Polish (Phase 8)**: Depends on all user stories.

### User Story Dependencies

- **US1 (P1)**: After Foundational. No dependency on other stories.
- **US2 (P2)**: After Foundational. Standalone, but manual testing is easiest after US1.
- **US3 (P3)**: Needs US2 (dishes to pick from) and US1 (targets for totals).
- **US4 (P4)**: Needs US3 (logged data) and US1 (targets).
- **US5 (P5)**: Needs US3 and US4's daily summary helpers.

### Within Each Story

- Tests are written first and fail until the implementation exists.
- Calculations and validation come before services.
- Services come before endpoints, and endpoints before pages.

### Parallel Opportunities

- Setup: T001, T002, and T004 can run together.
- Foundational: T006, T008, T011, T012, and T013 can run together after their prerequisites.
- US1: T016, T017, and T018 touch different files and can run together.
- US2: T028 and T030 can run together.
- US3: T036 can run alongside T035, which edits another file.
- Polish: T060 and T061 can run together.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (blocks all stories)
3. Complete Phase 3: US1 (sign-up, targets, edits, profile changes)
4. **Stop and validate** against US1's independent test and quickstart scenarios 1 to 3

### Incremental Delivery

1. Setup + Foundational: foundation ready
2. US1: MVP (accounts and targets)
3. US2: dish list and custom dishes
4. US3: meal and water logging
5. US4: daily gauges
6. US5: history charts
7. Polish: account deletion, hardening, validation

---

## Notes

- The starter dishes have one basis each (FR-008). Meal `basis` must equal the dish's basis, and an existing entry's basis cannot change (edited in data-model.md and contracts/http-api.md during this step).
- Pieces must be whole numbers, since no dish defines fractional pieces (spec edge case). This is a default; confirm it with the user.
- History charts (US5): each history period shows five graphs, one per nutrient (Calories, Carbs, Protein, Fat, Water). Each graph has one point per calendar day for the target in effect that day and for the actual intake, as shaded lines (FR-024, FR-029). Future days are not plotted. Period math lives in `nutrition_tracker/calculations.py` (T052); the period queries live in `nutrition_tracker/logs.py` (T053).
- Test file `tests/test_api_targets.py` is an addition to the test list in plan.md, so target endpoints get their own test file.
- Each `[P]` task edits a different file from other tasks in the same phase. Tasks that edit the same file (for example `validation.py` or `routes_api.py`) run in order.
- Commit after each task or logical group.
