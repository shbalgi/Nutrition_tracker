"""Meal entries, water logs, and summaries. Every query filters by user_id."""
from datetime import date

from .calculations import (
    NUTRIENTS,
    daily_totals,
    entry_nutrition,
    gauge,
    history_days,
    local_date_for,
    period_bounds,
)
from .db import get_db, utc_now_iso
from .dishes import find_dish
from .targets import get_targets, target_snapshots
from .validation import (
    NotFoundError,
    ValidationError,
    validate_date,
    validate_meal,
    validate_quantity,
    validate_water,
)

HISTORY_PERIODS = ("month", "quarter", "year")
MEAL_COLUMNS = (
    "id, local_date, logged_at, dish_name, dish_ref, basis, quantity, "
    "calories_kcal, carbs_g, protein_g, fat_g"
)


def user_timezone(user_id):
    row = get_db().execute("SELECT timezone FROM users WHERE id = ?", (user_id,)).fetchone()
    return row["timezone"]


def today_for(user_id):
    return local_date_for(user_timezone(user_id))


def resolve_date(user_id, raw):
    """Use the requested date, or today in the user's timezone when none is given."""
    return validate_date(raw) if raw else today_for(user_id)


def list_meals(user_id, local_date):
    rows = get_db().execute(
        f"SELECT {MEAL_COLUMNS} FROM meal_entries WHERE user_id = ? AND local_date = ? "
        "ORDER BY logged_at, id",
        (user_id, local_date),
    ).fetchall()
    return [dict(row) for row in rows]


def _meal_out(meal_id, user_id):
    row = get_db().execute(
        f"SELECT {MEAL_COLUMNS} FROM meal_entries WHERE id = ? AND user_id = ?",
        (meal_id, user_id),
    ).fetchone()
    return dict(row)


def add_meal(user_id, data):
    dish_ref = data.get("dish_ref")
    if not isinstance(dish_ref, str) or not dish_ref:
        raise ValidationError("Choose a dish.", "dish_ref")
    dish = find_dish(user_id, dish_ref)
    quantity = validate_meal(data, dish["basis"])
    nutrition = entry_nutrition(
        dish["carbs_per_unit"], dish["protein_per_unit"], dish["fat_per_unit"], quantity
    )
    local_date = resolve_date(user_id, data.get("date"))
    db = get_db()
    cursor = db.execute(
        """INSERT INTO meal_entries
           (user_id, local_date, logged_at, dish_ref, dish_name, basis, quantity,
            carbs_per_unit, protein_per_unit, fat_per_unit,
            calories_kcal, carbs_g, protein_g, fat_g)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, local_date, utc_now_iso(), dish["ref"], dish["name"], dish["basis"], quantity,
         dish["carbs_per_unit"], dish["protein_per_unit"], dish["fat_per_unit"],
         nutrition["calories_kcal"], nutrition["carbs_g"], nutrition["protein_g"],
         nutrition["fat_g"]),
    )
    db.commit()
    return _meal_out(cursor.lastrowid, user_id)


def update_meal(user_id, meal_id, data):
    row = get_db().execute(
        "SELECT * FROM meal_entries WHERE id = ? AND user_id = ?", (meal_id, user_id)
    ).fetchone()
    if row is None:
        raise NotFoundError("Meal entry not found.")
    if "basis" in data and data["basis"] != row["basis"]:
        raise ValidationError("The unit of an existing entry cannot be changed.", "basis")
    quantity = validate_quantity(data, row["basis"])
    nutrition = entry_nutrition(
        row["carbs_per_unit"], row["protein_per_unit"], row["fat_per_unit"], quantity
    )
    db = get_db()
    db.execute(
        """UPDATE meal_entries
           SET quantity = ?, calories_kcal = ?, carbs_g = ?, protein_g = ?, fat_g = ?
           WHERE id = ? AND user_id = ?""",
        (quantity, nutrition["calories_kcal"], nutrition["carbs_g"], nutrition["protein_g"],
         nutrition["fat_g"], meal_id, user_id),
    )
    db.commit()
    return _meal_out(meal_id, user_id)


def delete_meal(user_id, meal_id):
    cursor = get_db().execute(
        "DELETE FROM meal_entries WHERE id = ? AND user_id = ?", (meal_id, user_id)
    )
    get_db().commit()
    if cursor.rowcount == 0:
        raise NotFoundError("Meal entry not found.")


def list_water(user_id, local_date):
    rows = get_db().execute(
        "SELECT id, local_date, logged_at, amount_ml FROM water_logs "
        "WHERE user_id = ? AND local_date = ? ORDER BY logged_at, id",
        (user_id, local_date),
    ).fetchall()
    return [dict(row) for row in rows]


def _water_out(water_id, user_id):
    row = get_db().execute(
        "SELECT id, local_date, logged_at, amount_ml FROM water_logs WHERE id = ? AND user_id = ?",
        (water_id, user_id),
    ).fetchone()
    return dict(row)


def add_water(user_id, data):
    amount = validate_water(data)
    local_date = resolve_date(user_id, data.get("date"))
    db = get_db()
    cursor = db.execute(
        "INSERT INTO water_logs (user_id, local_date, logged_at, amount_ml) VALUES (?, ?, ?, ?)",
        (user_id, local_date, utc_now_iso(), amount),
    )
    db.commit()
    return _water_out(cursor.lastrowid, user_id)


def update_water(user_id, water_id, data):
    amount = validate_water(data)
    db = get_db()
    cursor = db.execute(
        "UPDATE water_logs SET amount_ml = ? WHERE id = ? AND user_id = ?",
        (amount, water_id, user_id),
    )
    db.commit()
    if cursor.rowcount == 0:
        raise NotFoundError("Water log not found.")
    return _water_out(water_id, user_id)


def delete_water(user_id, water_id):
    cursor = get_db().execute(
        "DELETE FROM water_logs WHERE id = ? AND user_id = ?", (water_id, user_id)
    )
    get_db().commit()
    if cursor.rowcount == 0:
        raise NotFoundError("Water log not found.")


def daily_summary(user_id, local_date):
    """Consumed versus target for each of the five nutrients on one day."""
    totals = daily_totals(list_meals(user_id, local_date), list_water(user_id, local_date))
    targets = get_targets(user_id)
    return {
        "date": local_date,
        "gauges": {key: gauge(totals[key], targets[key]) for key in NUTRIENTS},
    }


def _daily_rows(user_id, start, end):
    """One row per day that has any meal or water log in the range."""
    db = get_db()
    days = {}
    meal_rows = db.execute(
        """SELECT local_date, SUM(calories_kcal) AS calories_kcal, SUM(carbs_g) AS carbs_g,
                  SUM(protein_g) AS protein_g, SUM(fat_g) AS fat_g
           FROM meal_entries WHERE user_id = ? AND local_date BETWEEN ? AND ?
           GROUP BY local_date""",
        (user_id, start.isoformat(), end.isoformat()),
    ).fetchall()
    for row in meal_rows:
        days[row["local_date"]] = {"local_date": row["local_date"], "water_ml": 0,
                                   **{key: row[key] for key in NUTRIENTS if key != "water_ml"}}
    water_rows = db.execute(
        """SELECT local_date, SUM(amount_ml) AS water_ml FROM water_logs
           WHERE user_id = ? AND local_date BETWEEN ? AND ? GROUP BY local_date""",
        (user_id, start.isoformat(), end.isoformat()),
    ).fetchall()
    for row in water_rows:
        day = days.setdefault(row["local_date"], {
            "local_date": row["local_date"], "calories_kcal": 0, "carbs_g": 0,
            "protein_g": 0, "fat_g": 0,
        })
        day["water_ml"] = row["water_ml"]
    return list(days.values())


def history_summary(user_id, period, end_date_raw):
    if period not in HISTORY_PERIODS:
        raise ValidationError("Period must be month, quarter, or year.", "period")
    end_date = date.fromisoformat(resolve_date(user_id, end_date_raw))
    start, end = period_bounds(period, end_date)
    daily_rows = _daily_rows(user_id, start, end)
    return {
        "period": period,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "days": history_days(
            start, end, today_for(user_id), daily_rows,
            target_snapshots(user_id), get_targets(user_id),
        ),
        "empty": not daily_rows,
    }
