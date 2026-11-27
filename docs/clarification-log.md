# Clarification Log

Source: `specs/001-nutrition-tracker/spec.md`, section "Clarifications (Session 2026-11-26)".

## Clarification questions and answers

| # | Question | Answer (decision) | Where applied |
|---|---|---|---|
| C1 | Which inputs are needed for the calorie target? | Age and sex, in addition to weight, height, and goal. | FR-003, FR-005a |
| C2 | Which units for weight and height? | Imperial only: pounds and inches. | FR-005; Assumptions |
| C3 | How should users sign in? | Email and password. | FR-001 |
| C4 | How much should lose or gain change calories? | Minus or plus 500 kcal per day. | FR-003 |
| C5 | What happens when a dish used in past entries is deleted? | Archive it. Past entries keep their values. | FR-010; Edge Cases |
| C6 | What happens to data when an account is deleted? | Permanently and immediately delete all of the user's data. | FR-028 |

## Decisions made during planning and implementation

| # | Decision | Value |
|---|---|---|
| D1 | Stack selection (a JavaScript-first stack conflicted with the constitution and per-user accounts) | Python and Flask |
| D2 | Password minimum length | 8 characters |
| D3 | Whole-number pieces | Pieces must be whole numbers greater than 0 |
| D4 | Quantity upper bound | 10000 |
| D5 | Water range | 0 to 5000 ml |
| D6 | Low-calorie warning | Below 1000 kcal |
| D7 | Macro splits (protein/carbs/fat) | Lose 35/35/30, maintain 30/40/30, gain 25/45/30 |
| D8 | Timezone source for "today" and history | The profile timezone (resolved finding I1 from analysis) |

## Unresolved items

| # | Item | Status / impact |
|---|---|---|
| U1 | Whether the history nutrient selector should show all five nutrients at once. | Resolved. All five nutrients are shown as five graphs (FR-024). |
| U2 | Targets are stored as current values, not per day. | Resolved. Each past day keeps the target that applied on that day (FR-029, `target_snapshots`). |
| U3 | Starter dish nutrition values, including the 13 Indian dishes, are estimates. | Resolved (accepted). The project owner accepted the values as reference values sourced from USDA. |
| U4 | Age and weight plausibility ranges are set by the implementation, not by a stakeholder. | Resolved. The project owner confirmed the bounds in `nutrition_tracker/validation.py`. |
