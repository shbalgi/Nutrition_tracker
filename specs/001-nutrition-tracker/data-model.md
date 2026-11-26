# Data Model: Nutrition Tracker

**Feature**: [spec.md](./spec.md) | **Research**: [research.md](./research.md)

Storage is SQLite (see [research.md](./research.md) section 3). All tables except the starter dish list are scoped by `user_id`. Timestamps are ISO 8601 text in UTC.

## Entities

### User (`users`)

| Field | Type | Rules |
|-------|------|-------|
| id | INTEGER PK | Generated |
| email | TEXT UNIQUE | Required, valid format, lowercase, max 254 chars |
| password_hash | TEXT | Required; salted hash only (FR-001) |
| sex | TEXT | One of `female`, `male` (FR-005a) |
| age | INTEGER | 13–120 (FR-005a) |
| weight_lb | REAL | 50–1000 (FR-005) |
| height_in | REAL | 20–108 (FR-005) |
| goal | TEXT | One of `lose`, `maintain`, `gain` (FR-003) |
| timezone | TEXT | Valid IANA name such as `Asia/Kolkata`; set from the browser at registration and editable on the profile. Decides every local date (FR-019) |
| created_at | TEXT | Generated |

Deleting a user removes all rows owned by that user in every table (FR-028).

### Daily Targets (`targets`)

One row per user.

| Field | Type | Rules |
|-------|------|-------|
| user_id | INTEGER PK, FK users.id | |
| calories_kcal | REAL | ≥ 0 |
| carbs_g | REAL | ≥ 0 |
| protein_g | REAL | ≥ 0 |
| fat_g | REAL | ≥ 0 |
| water_ml | REAL | ≥ 0 |
| source | TEXT | `calculated` or `manual` (FR-004) |
| updated_at | TEXT | Generated |

A target set to 0 or missing shows "no target set" on the gauge (FR-021).

### Target Snapshot (`target_snapshots`)

One row per user per local date on which targets were saved, recalculated, or created at registration. Used by history so each past day shows the target in effect on that day (FR-029).

| Field | Type | Rules |
|-------|------|-------|
| user_id | INTEGER, FK users.id | Cascades on user delete |
| effective_date | TEXT | `YYYY-MM-DD` in the user's timezone; primary key with user_id |
| calories_kcal, carbs_g, protein_g, fat_g, water_ml | REAL | ≥ 0 |

### Custom Dish (`custom_dishes`)

| Field | Type | Rules |
|-------|------|-------|
| id | INTEGER PK | |
| user_id | INTEGER FK users.id | Required |
| name | TEXT | Required, 1–80 chars, unique per user among active dishes |
| basis | TEXT | One of `gram`, `cup`, `piece` (FR-011) |
| carbs_per_unit | REAL | ≥ 0, ≤ 1000 |
| protein_per_unit | REAL | ≥ 0, ≤ 1000 |
| fat_per_unit | REAL | ≥ 0, ≤ 1000 |
| archived | INTEGER | 0 or 1. Deleting a dish sets it to 1 (FR-010) |
| created_at / updated_at | TEXT | Generated |

Values are per one unit of the basis: per 1 gram, per 1 cup, or per 1 piece.

### Starter Dish (read-only, `data/starter_dishes.json`)

Not stored in the database. Loaded at startup.

| Field | Type | Rules |
|-------|------|-------|
| id | TEXT | Stable identifier such as `starter-oatmeal` |
| name | TEXT | Required |
| basis | TEXT | One of `gram`, `cup`, `piece`; one basis per dish (FR-008) |
| carbs_per_unit / protein_per_unit / fat_per_unit | REAL | ≥ 0 |

The dish picker shows starter dishes plus the user's non-archived custom dishes.

### Meal Entry (`meal_entries`)

| Field | Type | Rules |
|-------|------|-------|
| id | INTEGER PK | |
| user_id | INTEGER FK users.id | Required |
| local_date | TEXT | `YYYY-MM-DD` in the user's timezone at logging time |
| logged_at | TEXT | UTC timestamp |
| dish_ref | TEXT | `starter:<id>` or `custom:<id>` |
| dish_name | TEXT | Snapshot of the name at logging time |
| basis | TEXT | Unit used: `gram`, `cup`, or `piece`; must equal the dish's basis |
| quantity | REAL | > 0, ≤ 10000; a whole number when basis is `piece` |
| calories_kcal | REAL | Snapshot, computed at logging time |
| carbs_g / protein_g / fat_g | REAL | Snapshot, computed at logging time (FR-010) |

Nutrition is stored as a snapshot so later dish edits or archiving do not change past entries.

### Water Log (`water_logs`)

| Field | Type | Rules |
|-------|------|-------|
| id | INTEGER PK | |
| user_id | INTEGER FK users.id | Required |
| local_date | TEXT | `YYYY-MM-DD` in the user's timezone |
| logged_at | TEXT | UTC timestamp |
| amount_ml | REAL | > 0, ≤ 5000 |

## Derived values (not stored)

- **Daily totals**: sum of `meal_entries` and `water_logs` for one `user_id` and one `local_date`.
- **Gauge percentage**: consumed ÷ target × 100, shown above 100% with an over-target flag (FR-020).
- **Period summaries**: every period returns one entry per calendar day with the five nutrient totals and that day's five targets (the target in effect on that day, from Target Snapshot; FR-029). Days after today have `null` actuals.

## Relationships

- User 1 — 1 Targets
- User 1 — many Custom Dishes
- User 1 — many Meal Entries
- User 1 — many Water Logs
- Meal Entry → Custom Dish or Starter Dish via `dish_ref` (no foreign key for starter dishes; an archived custom dish keeps its snapshot)

## Indexes

- `meal_entries(user_id, local_date)`
- `water_logs(user_id, local_date)`
- `custom_dishes(user_id, archived)`
