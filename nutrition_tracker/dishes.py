"""Starter and custom dishes. Every custom-dish query filters by user_id."""
import json
import sqlite3
from functools import lru_cache
from pathlib import Path

from .db import get_db, utc_now_iso
from .validation import ConflictError, NotFoundError, validate_dish

STARTER_PATH = Path(__file__).parent / "data" / "starter_dishes.json"
NUTRIENT_FIELDS = ("carbs_per_unit", "protein_per_unit", "fat_per_unit")


@lru_cache(maxsize=1)
def load_starter_dishes():
    with STARTER_PATH.open(encoding="utf-8") as handle:
        starters = json.load(handle)
    return tuple(
        {
            "ref": f"starter:{item['id']}",
            "source": "starter",
            "name": item["name"],
            "basis": item["basis"],
            "carbs_per_unit": item["carbs_per_unit"],
            "protein_per_unit": item["protein_per_unit"],
            "fat_per_unit": item["fat_per_unit"],
        }
        for item in starters
    )


def _custom_to_dict(row):
    return {
        "id": row["id"],
        "ref": f"custom:{row['id']}",
        "source": "custom",
        "name": row["name"],
        "basis": row["basis"],
        "carbs_per_unit": row["carbs_per_unit"],
        "protein_per_unit": row["protein_per_unit"],
        "fat_per_unit": row["fat_per_unit"],
    }


def list_dishes(user_id):
    rows = get_db().execute(
        "SELECT * FROM custom_dishes WHERE user_id = ? AND archived = 0 ORDER BY lower(name)",
        (user_id,),
    ).fetchall()
    return list(load_starter_dishes()) + [_custom_to_dict(row) for row in rows]


def get_custom_dish(user_id, dish_id):
    row = get_db().execute(
        "SELECT * FROM custom_dishes WHERE id = ? AND user_id = ? AND archived = 0",
        (dish_id, user_id),
    ).fetchone()
    if row is None:
        raise NotFoundError("Dish not found.")
    return _custom_to_dict(row)


def find_dish(user_id, dish_ref):
    """Resolve a dish_ref such as starter:banana or custom:4 for this user only."""
    kind, _, key = dish_ref.partition(":")
    if kind == "starter":
        for dish in load_starter_dishes():
            if dish["ref"] == dish_ref:
                return dish
    elif kind == "custom" and key.isdigit():
        return get_custom_dish(user_id, int(key))
    raise NotFoundError("Dish not found.", "dish_ref")


def create_custom_dish(user_id, data):
    fields = validate_dish(data)
    now = utc_now_iso()
    db = get_db()
    try:
        cursor = db.execute(
            """INSERT INTO custom_dishes
               (user_id, name, basis, carbs_per_unit, protein_per_unit, fat_per_unit,
                archived, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?)""",
            (user_id, fields["name"], fields["basis"], fields["carbs_per_unit"],
             fields["protein_per_unit"], fields["fat_per_unit"], now, now),
        )
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        raise ConflictError("You already have a dish with this name.", "name")
    return get_custom_dish(user_id, cursor.lastrowid)


def update_custom_dish(user_id, dish_id, data):
    current = get_custom_dish(user_id, dish_id)
    merged = {key: current[key] for key in ("name", "basis", *NUTRIENT_FIELDS)}
    merged.update({key: data[key] for key in merged if key in data})
    fields = validate_dish(merged)
    db = get_db()
    try:
        db.execute(
            """UPDATE custom_dishes
               SET name = ?, basis = ?, carbs_per_unit = ?, protein_per_unit = ?,
                   fat_per_unit = ?, updated_at = ?
               WHERE id = ? AND user_id = ? AND archived = 0""",
            (fields["name"], fields["basis"], fields["carbs_per_unit"],
             fields["protein_per_unit"], fields["fat_per_unit"], utc_now_iso(),
             dish_id, user_id),
        )
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        raise ConflictError("You already have a dish with this name.", "name")
    return get_custom_dish(user_id, dish_id)


def archive_custom_dish(user_id, dish_id):
    """Archive instead of deleting so past meal entries keep their dish name."""
    get_custom_dish(user_id, dish_id)
    db = get_db()
    db.execute(
        "UPDATE custom_dishes SET archived = 1, updated_at = ? WHERE id = ? AND user_id = ?",
        (utc_now_iso(), dish_id, user_id),
    )
    db.commit()
