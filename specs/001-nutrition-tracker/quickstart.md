# Quickstart: Nutrition Tracker

**Feature**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Contracts**: [contracts/http-api.md](./contracts/http-api.md)

Use this guide to run the app and check the main behavior end to end.

## Prerequisites

- Python 3.11 or newer
- Windows, macOS, or Linux with a modern browser (Chrome, Edge, Firefox, or Safari)

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
$env:SECRET_KEY = "dev-only-change-me"
```

`tzdata` is needed on Windows for timezone names. The Tailwind stylesheet is already compiled and committed. To rebuild it after changing templates or `src/input.css`, use the Tailwind standalone CLI (T004):

```powershell
tailwindcss -i src\input.css -o nutrition_tracker\static\css\app.css --minify
```

## Run the tests

```powershell
pytest
```

Expected: all unit tests (targets, macros, validation) and endpoint tests (auth, dishes, meals, water, summaries) pass.

## Run the app

```powershell
flask --app nutrition_tracker run --debug
```

Open http://127.0.0.1:5000.

## Validation scenarios

| # | Steps | Expected result |
|---|-------|-----------------|
| 1 | Register with email, password (8+ characters), age 30, female, 150 lb, 65 in, goal lose | Targets appear, calories about 1,180 kcal (maintenance at activity factor 1.2, minus 500), with macro grams and water in ml |
| 2 | Register with weight `abc` | 400 response; the message names `weight_lb`; no account created |
| 3 | Open `/targets`, change calories to 1800 | Saved; `source` shows manual; the dashboard uses 1800 |
| 4 | On `/dishes`, add a custom dish "Protein bar", basis piece, 20 g carbs, 20 g protein, 7 g fat | Dish appears in the picker |
| 5 | On `/log`, add 2 pieces of "Protein bar" and 1 starter dish | Entry totals are correct; daily totals update immediately (FR-017) |
| 6 | Edit the entry quantity to 3; delete the water log | Totals match the new values |
| 7 | Delete the custom dish "Protein bar" | Dish is hidden from the picker; existing entry still shows its original nutrition (FR-010) |
| 8 | Log a meal late in the evening in a non-UTC timezone | It counts toward that local date, not the UTC date (FR-020) |
| 9 | Sign in as a second user and request the first user's entry by ID | 404 Not Found; no data shown (FR-002) |
| 10 | Open `/history?period=quarter` for a period with no data | Empty-state message shown (FR-025) |
| 11 | Resize the browser to phone width | Layout stays usable (FR-026) |
| 12 | Delete the account | Signed out; the user cannot sign in again; their data is gone (FR-028) |

## Done check

- `pytest` passes.
- All 12 scenarios behave as expected.
- No stack traces or SQL appear in any error message.
