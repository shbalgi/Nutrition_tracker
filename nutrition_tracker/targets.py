"""Daily targets: reading, manual edits, recalculation from the profile, and profile saves."""
from .calculations import calculate_targets, local_date_for
from .db import get_db, utc_now_iso
from .validation import NotFoundError

TARGET_COLUMNS = ("calories_kcal", "carbs_g", "protein_g", "fat_g", "water_ml")
PROFILE_COLUMNS = ("sex", "age", "weight_lb", "height_in", "goal")
LOW_CALORIE_WARNING_KCAL = 1000


def get_targets(user_id):
    row = get_db().execute(
        "SELECT calories_kcal, carbs_g, protein_g, fat_g, water_ml, source "
        "FROM targets WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    if row is None:
        raise NotFoundError("Targets were not found for this account.")
    targets = dict(row)
    targets["low_calorie_warning"] = targets["calories_kcal"] < LOW_CALORIE_WARNING_KCAL
    return targets


def get_profile(user_id):
    row = get_db().execute(
        "SELECT sex, age, weight_lb, height_in, goal, timezone FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return dict(row)


def record_snapshot(user_id):
    """Store the current targets as today's snapshot (one per local day), so past days keep their own target."""
    db = get_db()
    timezone_name = db.execute("SELECT timezone FROM users WHERE id = ?", (user_id,)).fetchone()["timezone"]
    columns = ", ".join(TARGET_COLUMNS)
    db.execute(
        f"""INSERT OR REPLACE INTO target_snapshots (user_id, effective_date, {columns})
            SELECT user_id, ?, {columns} FROM targets WHERE user_id = ?""",
        (local_date_for(timezone_name), user_id),
    )


def target_snapshots(user_id):
    """All of a user's target snapshots, oldest first, shaped for calculations.target_on."""
    rows = get_db().execute(
        f"SELECT effective_date, {', '.join(TARGET_COLUMNS)} FROM target_snapshots "
        "WHERE user_id = ? ORDER BY effective_date",
        (user_id,),
    ).fetchall()
    return [
        {"effective_date": row["effective_date"], "values": {key: row[key] for key in TARGET_COLUMNS}}
        for row in rows
    ]


def _ensure_baseline_snapshot(user_id):
    """Accounts created before snapshots existed: their current targets were in effect since account creation."""
    db = get_db()
    if db.execute("SELECT 1 FROM target_snapshots WHERE user_id = ? LIMIT 1", (user_id,)).fetchone():
        return
    columns = ", ".join(TARGET_COLUMNS)
    db.execute(
        f"""INSERT INTO target_snapshots (user_id, effective_date, {columns})
            SELECT targets.user_id, substr(users.created_at, 1, 10), {columns}
            FROM targets JOIN users ON users.id = targets.user_id WHERE targets.user_id = ?""",
        (user_id,),
    )


def _write_targets(user_id, values, source):
    _ensure_baseline_snapshot(user_id)
    assignments = ", ".join(f"{column} = ?" for column in values)
    get_db().execute(
        f"UPDATE targets SET {assignments}, source = ?, updated_at = ? WHERE user_id = ?",
        (*values.values(), source, utc_now_iso(), user_id),
    )
    record_snapshot(user_id)



def save_manual_targets(user_id, updates):
    """Save only the fields the user sent. Column names come from validated keys, never raw input."""
    _write_targets(user_id, updates, "manual")
    get_db().commit()
    return get_targets(user_id)


def recalculate_targets(user_id):
    profile = dict(
        get_db().execute(
            "SELECT sex, age, weight_lb, height_in, goal FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    )
    _write_targets(user_id, calculate_targets(profile), "calculated")
    get_db().commit()
    return get_targets(user_id)


def update_profile(user_id, profile):
    """Save profile fields. Targets are recalculated unless the user has manual targets."""
    db = get_db()
    db.execute(
        "UPDATE users SET sex = ?, age = ?, weight_lb = ?, height_in = ?, goal = ? WHERE id = ?",
        (*(profile[column] for column in PROFILE_COLUMNS), user_id),
    )
    if "timezone" in profile:
        db.execute("UPDATE users SET timezone = ? WHERE id = ?", (profile["timezone"], user_id))

    if get_targets(user_id)["source"] == "manual":
        db.commit()
        return {"needs_confirmation": True, **get_targets(user_id)}

    _write_targets(user_id, calculate_targets(profile), "calculated")
    db.commit()
    return {"needs_confirmation": False, **get_targets(user_id)}
