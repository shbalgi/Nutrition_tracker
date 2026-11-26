# Contracts: Nutrition Tracker HTTP Interface

**Feature**: [spec.md](../spec.md) | **Data model**: [data-model.md](../data-model.md)

All endpoints return JSON for `/api/*` and HTML for page routes. Errors use `{"error": "<plain message>", "field": "<name or null>"}` with status 400 (validation), 401 (not signed in), 404 (not found, also used for another user's record), or 409 (duplicate email or dish name). Errors never include stack traces or SQL (constitution II and IV).

Every `/api/*` endpoint except auth requires a signed-in session (FR-001).

## Pages

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard: daily gauges for the local "today" (FR-019–FR-021) |
| GET | `/log?date=YYYY-MM-DD` | Daily log with meal and water entries |
| GET | `/history?period=month\|quarter\|year` | History charts (FR-022–FR-025) |
| GET | `/dishes` | Starter and custom dish list with add/edit form |
| GET | `/targets` | Target view and edit form |
| GET | GET | `/login` | Sign-in form (FR-001) |
| GET | `/register` | Sign-up form with profile fields (FR-001, FR-003, FR-005, FR-005a) |
| `/account` | Account page with delete-account action |

## Auth

| Method | Path | Body | Success |
|--------|------|------|---------|
| POST | `/api/auth/register` | `email`, `password`, `sex`, `age`, `weight_lb`, `height_in`, `goal` | 201; creates user and calculated targets |
| POST | `/api/auth/login` | `email`, `password` | 200 |
| POST | `/api/auth/logout` | — | 204 |
| DELETE | `/api/account` | `password` (re-confirm) | 204; deletes all user data (FR-028) |

Validation: email format and length; password minimum 8 characters; sex, age, weight, height, and goal per [data-model.md](../data-model.md). Login failures return the same message for wrong email or password.

## Targets

| Method | Path | Body | Success |
|--------|------|------|---------|
| GET | `/api/targets` | — | 200 with `calories_kcal`, `carbs_g`, `protein_g`, `fat_g`, `water_ml`, `source`, `low_calorie_warning` (true when calories are under 1000 kcal; the value is still saved) |
| PUT | `/api/targets` | any of the five target fields | 200; sets `source` to `manual` (FR-004, FR-006) |
| POST | `/api/targets/recalculate` | — | 200; recomputes from profile and sets `source` to `calculated` |
| GET | `/api/profile` | — | 200; returns `sex`, `age`, `weight_lb`, `height_in`, `goal`, `timezone` (used to pre-fill the profile form) |
| PUT | `/api/profile` | `age`, `sex`, `weight_lb`, `height_in`, `goal` | 200; saves profile. If no target is manual, targets are recalculated. If any target is manual, targets are kept and the response has `needs_confirmation: true` until the user calls recalculate (FR-004, US1 scenario 3) |

## Dishes

| Method | Path | Body | Success |
|--------|------|------|---------|
| GET | `/api/dishes` | — | 200; starter dishes plus the user's non-archived custom dishes |
| POST | `/api/dishes` | `name`, `basis`, `carbs_per_unit`, `protein_per_unit`, `fat_per_unit` | 201 |
| PUT | `/api/dishes/{id}` | any of the dish fields | 200 (custom dishes only; starter dishes return 404) |
| DELETE | `/api/dishes/{id}` | — | 204; archives the dish, past entries unchanged (FR-010) |

## Meal entries

| Method | Path | Body | Success |
|--------|------|------|---------|
| GET | `/api/meals?date=YYYY-MM-DD` | — | 200; entries for that local date |
| POST | `/api/meals` | `dish_ref`, `basis`, `quantity` | 201; nutrition computed by the server (FR-011, FR-017) |
| PUT | `/api/meals/{id}` | `quantity` | 200; recomputes nutrition from the entry's stored per-unit values (FR-010) |
| DELETE | `/api/meals/{id}` | — | 204 |

`basis` must equal the dish's single basis (FR-011). `quantity` must be greater than 0 and at most 10000. Pieces must be whole numbers, since no dish defines fractional pieces. The basis of an existing entry cannot be changed.

## Water logs

| Method | Path | Body | Success |
|--------|------|------|---------|
| GET | `/api/water?date=YYYY-MM-DD` | — | 200 |
| POST | `/api/water` | `amount_ml` | 201 (FR-015) |
| PUT | `/api/water/{id}` | `amount_ml` | 200 |
| DELETE | `/api/water/{id}` | — | 204 |

## Summaries

| Method | Path | Query | Success |
|--------|------|-------|---------|
| GET | `/api/summary/daily` | `date` | 200; consumed vs. target for each of the five nutrients, with percentage and `over_target` flag (FR-019–FR-021) |
| GET | `/api/summary/history` | `period` (month, quarter, year), `end_date` | 200 with `{period, start_date, end_date, days, empty}`: `days` holds one entry per calendar day with the five nutrient totals, that day's five `targets` (the target in effect on that day), and `null` actuals for future days; `empty` is true when the period has no logs (FR-023–FR-025, FR-029) |

All dates use the user's profile timezone (`User.timezone`, a valid IANA name such as `Asia/Kolkata`). It is set at registration and changed through `PUT /api/profile`. An invalid value returns 400 naming `timezone`. Requests do not send a timezone.
