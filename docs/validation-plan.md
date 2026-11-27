# Validation Plan

Expected outcomes below are the behavior the spec requires. The "Automated" column names a test in the current suite that covers the case. Rows marked **Manual** are checked by hand using `specs/001-nutrition-tracker/quickstart.md`.

## Targets

| Case | Input | Expected outcome | Automated |
|---|---|---|---|
| Normal | Age 30, male, 180 lb, 70 in, maintain | Five targets shown; calories equal the maintenance estimate | `tests/test_calculations.py`, `tests/test_api_targets.py` |
| Normal | Same, goal lose | Calories = maintenance minus 500 | `tests/test_calculations.py` |
| Normal | Same, goal gain | Calories = maintenance plus 500 | `tests/test_calculations.py` |
| Invalid | Weight 0 | Rejected, message names `weight_lb`, old values kept | **Manual** |
| Invalid | Height negative | Rejected, message names `height_in` | **Manual** |
| Invalid | Weight empty or non-numeric | Rejected, field named | **Manual** |
| Boundary | Weight at lower and upper plausible limits | Accepted | **Manual** |
| Boundary | Weight just outside the plausible range | Rejected with the field named | **Manual** |
| Invalid | Target update with empty value; negative target | Rejected with field named | `tests/test_api_targets.py` |
| Edge | Edit Protein manually, then change weight | Recalculated; user asked before replacing manual values | `tests/test_api_targets.py` |
| Edge | Calorie target set to 0 | Gauge shows "no target set" (FR-021) | **Manual** |

## Dishes

| Case | Input | Expected outcome | Automated |
|---|---|---|---|
| Normal | Starter list | At least 15 dishes; each has nutrients and basis | `tests/test_api_dishes.py` |
| Normal | Add "Oatmeal", 27 g carbs, 5 g protein, 3 g fat, per cup | Dish listed with unit "cup" | `tests/test_api_dishes.py` |
| Normal | Edit protein of a custom dish | Saved; logged entries keep old values (FR-010) | **Manual** |
| Invalid | Empty name | Error on `name`; not saved | **Manual** |
| Invalid | Negative carbs | Error on `carbs`; not saved | `tests/test_api_dishes.py` |
| Boundary | Carbs = 0 | Accepted (zero is a valid nutrient value) | **Manual** |
| Edge | Delete a dish used in past entries | Dish archived; hidden from new entries; past entries unchanged | `tests/test_api_dishes.py` |

## Logging

| Case | Input | Expected outcome | Automated |
|---|---|---|---|
| Normal | 2 pieces of a 1 g carb, 6 g protein, 5 g fat piece | Protein 12 g; calories = 4×2 + 4×12 + 9×10 = 146 kcal | `tests/test_api_logs.py`, `tests/test_calculations.py` |
| Normal | Change quantity from 1 to 2 cups | Entry and daily totals recalculated | `tests/test_api_logs.py` |
| Normal | Delete a meal | Totals fall by its values | **Manual** |
| Normal | Two water logs of 250 ml | Total 500 ml | **Manual** |
| Invalid | Meal with a unit the dish does not allow | Rejected | `tests/test_api_logs.py` |
| Invalid | Quantity 0 or blank | Rejected, field `quantity` named | **Manual** |
| Invalid | Quantity negative | Rejected | **Manual** |
| Boundary | Quantity at 10000 | Accepted | **Manual** |
| Boundary | Quantity above 10000 | Rejected | **Manual** |
| Boundary | Water 0 and 5000 ml | Accepted | **Manual** |
| Boundary | Water 5001 ml | Rejected | **Manual** |
| Edge | Pieces as 0.5 | Rejected (pieces must be whole numbers, D3) | **Manual** |
| Edge | Cups as 0.5 | Accepted | **Manual** |
| Edge | 30 or more entries in one day | All listed; totals correct | **Manual** |

## Dashboard and timezone

| Case | Input | Expected outcome | Automated |
|---|---|---|---|
| Normal | Protein target 100 g, 60 g consumed | 60% | **Manual** |
| Normal | Calories target 2000, consumed 2300 | 115%, over-target indicator | **Manual** |
| Normal | Totals compared with targets | Consumed vs. target shown for each nutrient | `tests/test_api_logs.py` |
| Normal | No logs today | All gauges 0% | **Manual** |
| Edge | Local time already the next day | Meal counts toward the new local date | **Manual** |
| Edge | Consumed value above 100% of target | Percentage not capped | **Manual** |

## History

| Case | Input | Expected outcome | Automated |
|---|---|---|---|
| Normal | Month with logs | One value per day; days with logs shown | `tests/test_api_logs.py` |
| Normal | Quarter request | One entry per calendar day in the quarter | `tests/test_calculations.py` |
| Invalid | `period=week` | 400 naming `period` | `tests/test_api_logs.py` |
| Boundary | Days after today | Not plotted (`null`) | `tests/test_calculations.py` |
| Boundary | Unlogged past days | Counted as zero | `tests/test_calculations.py` |
| Edge | No data at all | Empty-state message per period (FR-025) | Manual |
| Edge | History graphs | Five graphs, each with target and actual lines; past days use their own target (U1, U2) | Manual |

## Accounts and security

| Case | Input | Expected outcome | Automated |
|---|---|---|---|
| Normal | Register and sign in | Session created; pages load | `tests/test_api_targets.py` |
| Invalid | Password under 8 characters | Rejected, field `password` named | **Manual** |
| Invalid | Wrong password at sign-in | Rejected with a generic message | `tests/test_api_auth.py` |
| Invalid | Form-encoded POST to `/api/*` | Rejected (CSRF guard) | `tests/test_api_auth.py` |
| Security | User A requests user B's dish or log by ID | 404 "not found" (FR-002) | `tests/test_api_dishes.py`, `tests/test_api_logs.py` |
| Security | Stored password | Salted hash only, never plain text | **Manual** |
| Normal | Delete account with correct password | User and all child rows removed; session cleared; login fails | `tests/test_api_auth.py` |
| Invalid | Delete account with wrong password | Nothing deleted | `tests/test_api_auth.py` |
| Security | Error response | No traceback or SQL in body (FR-027) | **Manual** |

## Responsiveness and usability

| Case | Expected outcome | Method |
|---|---|---|
| Phone width (390 px) | All pages readable; no horizontal scroll | Playwright check on history at 390 px (no page errors) |
| Desktop width | Layout uses the wide container | Manual |
| Form labels | Every input has a label | Manual review |
