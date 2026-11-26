"""JSON API for sign-in, sign-out, targets, dishes, logs, and summaries."""
from flask import Blueprint, jsonify, request

from .auth import (
    AuthError,
    current_user_id,
    delete_account,
    login_required,
    register_user,
    sign_in,
    sign_out,
    verify_password,
)
from .db import get_db
from .dishes import archive_custom_dish, create_custom_dish, list_dishes, update_custom_dish
from .logs import (
    add_meal,
    add_water,
    daily_summary,
    delete_meal,
    delete_water,
    history_summary,
    list_meals,
    list_water,
    resolve_date,
    update_meal,
    update_water,
)
from .targets import get_profile, get_targets, recalculate_targets, save_manual_targets, update_profile
from .validation import (
    ValidationError,
    validate_email,
    validate_password,
    validate_profile,
    validate_targets,
)

api_bp = Blueprint("api", __name__)


def _json_body():
    return request.get_json(silent=True) or {}


@api_bp.post("/auth/register")
def register():
    data = _json_body()
    email = validate_email(data)
    password = validate_password(data)
    profile = validate_profile(data)
    profile.setdefault("timezone", "UTC")
    user_id = register_user(email, password, profile)
    sign_in(user_id)
    return jsonify({"ok": True}), 201


@api_bp.post("/auth/login")
def login():
    data = _json_body()
    email = validate_email(data)
    password = data.get("password")
    if not isinstance(password, str) or not password:
        raise ValidationError("Password is required.", "password")
    user = get_db().execute(
        "SELECT id, password_hash FROM users WHERE email = ?", (email,)
    ).fetchone()
    if user is None or not verify_password(user["password_hash"], password):
        raise AuthError("Email or password is incorrect.")
    sign_in(user["id"])
    return jsonify({"ok": True}), 200


@api_bp.post("/auth/logout")
def logout():
    sign_out()
    return "", 204


@api_bp.get("/targets")
@login_required
def read_targets():
    return jsonify(get_targets(_user_id())), 200


@api_bp.put("/targets")
@login_required
def edit_targets():
    updates = validate_targets(_json_body())
    return jsonify(save_manual_targets(_user_id(), updates)), 200


@api_bp.post("/targets/recalculate")
@login_required
def recalculate():
    return jsonify(recalculate_targets(_user_id())), 200


@api_bp.get("/profile")
@login_required
def read_profile():
    return jsonify(get_profile(_user_id())), 200


@api_bp.put("/profile")
@login_required
def edit_profile():
    profile = validate_profile(_json_body())
    return jsonify(update_profile(_user_id(), profile)), 200


@api_bp.get("/dishes")
@login_required
def read_dishes():
    return jsonify(list_dishes(_user_id())), 200


@api_bp.post("/dishes")
@login_required
def add_dish():
    return jsonify(create_custom_dish(_user_id(), _json_body())), 201


@api_bp.put("/dishes/<int:dish_id>")
@login_required
def edit_dish(dish_id):
    return jsonify(update_custom_dish(_user_id(), dish_id, _json_body())), 200


@api_bp.delete("/dishes/<int:dish_id>")
@login_required
def remove_dish(dish_id):
    archive_custom_dish(_user_id(), dish_id)
    return "", 204


@api_bp.get("/meals")
@login_required
def read_meals():
    user_id = _user_id()
    return jsonify(list_meals(user_id, resolve_date(user_id, request.args.get("date")))), 200


@api_bp.post("/meals")
@login_required
def add_meal_entry():
    return jsonify(add_meal(_user_id(), _json_body())), 201


@api_bp.put("/meals/<int:meal_id>")
@login_required
def edit_meal(meal_id):
    return jsonify(update_meal(_user_id(), meal_id, _json_body())), 200


@api_bp.delete("/meals/<int:meal_id>")
@login_required
def remove_meal(meal_id):
    delete_meal(_user_id(), meal_id)
    return "", 204


@api_bp.get("/water")
@login_required
def read_water():
    user_id = _user_id()
    return jsonify(list_water(user_id, resolve_date(user_id, request.args.get("date")))), 200


@api_bp.post("/water")
@login_required
def add_water_entry():
    return jsonify(add_water(_user_id(), _json_body())), 201


@api_bp.put("/water/<int:water_id>")
@login_required
def edit_water(water_id):
    return jsonify(update_water(_user_id(), water_id, _json_body())), 200


@api_bp.delete("/water/<int:water_id>")
@login_required
def remove_water(water_id):
    delete_water(_user_id(), water_id)
    return "", 204


@api_bp.get("/summary/daily")
@login_required
def read_daily_summary():
    user_id = _user_id()
    return jsonify(daily_summary(user_id, resolve_date(user_id, request.args.get("date")))), 200


@api_bp.get("/summary/history")
@login_required
def read_history_summary():
    return jsonify(history_summary(
        _user_id(), request.args.get("period", ""), request.args.get("end_date")
    )), 200


@api_bp.delete("/account")
@login_required
def remove_account():
    data = _json_body()
    password = data.get("password")
    if not isinstance(password, str) or not password:
        raise ValidationError("Password is required.", "password")
    delete_account(_user_id(), password)
    return "", 204


def _user_id():
    return current_user_id()
