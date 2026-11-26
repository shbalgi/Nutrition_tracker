"""Sign-in helpers: salted password hashes, session state, and the login guard."""
from functools import wraps

import sqlite3

from flask import jsonify, redirect, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .calculations import calculate_targets
from .db import get_db, utc_now_iso
from .targets import record_snapshot
from .validation import ApiError, ConflictError


class AuthError(ApiError):
    status = 401


def register_user(email, password, profile):
    """Create the user and calculated targets in one transaction. Returns the new user id."""
    db = get_db()
    try:
        cursor = db.execute(
            """INSERT INTO users (email, password_hash, sex, age, weight_lb, height_in,
                   goal, timezone, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                email,
                hash_password(password),
                profile["sex"],
                profile["age"],
                profile["weight_lb"],
                profile["height_in"],
                profile["goal"],
                profile["timezone"],
                utc_now_iso(),
            ),
        )
    except sqlite3.IntegrityError:
        db.rollback()
        raise ConflictError("An account with this email already exists.", "email")
    user_id = cursor.lastrowid
    values = calculate_targets(profile)
    db.execute(
        """INSERT INTO targets (user_id, calories_kcal, carbs_g, protein_g, fat_g,
               water_ml, source, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, 'calculated', ?)""",
        (
            user_id,
            values["calories_kcal"],
            values["carbs_g"],
            values["protein_g"],
            values["fat_g"],
            values["water_ml"],
            utc_now_iso(),
        ),
    )
    record_snapshot(user_id)
    db.commit()
    return user_id


def hash_password(password):
    return generate_password_hash(password)


def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)


def sign_in(user_id):
    session.clear()
    session["user_id"] = user_id


def sign_out():
    session.clear()


def delete_account(user_id, password):
    """Permanently delete the account after the password is confirmed. Related rows cascade."""
    db = get_db()
    row = db.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None or not verify_password(row["password_hash"], password):
        raise AuthError("Password is incorrect.", "password")
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    sign_out()


def current_user_id():
    return session.get("user_id")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user_id() is None:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Please sign in to continue.", "field": None}), 401
            return redirect(url_for("pages.login"))
        return view(*args, **kwargs)

    return wrapped
