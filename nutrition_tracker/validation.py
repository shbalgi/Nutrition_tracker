"""Input validation. Every error names its field and uses plain language."""
import math
import re
from datetime import date
from zoneinfo import ZoneInfo

from flask import jsonify

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DISH_BASES = ("gram", "cup", "piece")
SEXES = ("female", "male")
GOALS = ("lose", "maintain", "gain")
MIN_PASSWORD_LENGTH = 8


class ApiError(Exception):
    status = 400

    def __init__(self, message, field=None):
        super().__init__(message)
        self.message = message
        self.field = field


class ValidationError(ApiError):
    status = 400


class ConflictError(ApiError):
    status = 409


class NotFoundError(ApiError):
    status = 404


def error_response(err):
    return jsonify({"error": err.message, "field": err.field}), err.status


def _raw(data, field):
    value = data.get(field)
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    return value


def required_text(data, field, label, max_length):
    value = _raw(data, field)
    if value is None:
        raise ValidationError(f"{label} is required.", field)
    if not isinstance(value, str):
        raise ValidationError(f"{label} must be text.", field)
    value = value.strip()
    if len(value) > max_length:
        raise ValidationError(f"{label} must be {max_length} characters or fewer.", field)
    return value


def parse_number(data, field, label, minimum=None, maximum=None):
    value = _raw(data, field)
    if value is None or isinstance(value, bool):
        raise ValidationError(f"{label} is required.", field)
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a number.", field)
    if not math.isfinite(number):
        raise ValidationError(f"{label} must be a number.", field)
    if minimum is not None and number < minimum:
        raise ValidationError(f"{label} must be {minimum:g} or more.", field)
    if maximum is not None and number > maximum:
        raise ValidationError(f"{label} must be {maximum:g} or less.", field)
    return number


def parse_int(data, field, label, minimum=None, maximum=None):
    number = parse_number(data, field, label, minimum, maximum)
    if not number.is_integer():
        raise ValidationError(f"{label} must be a whole number.", field)
    return int(number)


def parse_choice(data, field, label, choices):
    value = _raw(data, field)
    if value is None:
        raise ValidationError(f"{label} is required.", field)
    if value not in choices:
        raise ValidationError(f"{label} must be one of: {', '.join(choices)}.", field)
    return value


def parse_timezone(data, field="timezone"):
    value = required_text(data, field, "Time zone", 64)
    try:
        ZoneInfo(value)
    except (ValueError, TypeError, OSError, KeyError):
        raise ValidationError("Time zone must be a valid name such as Asia/Kolkata.", field)
    return value


def validate_email(data):
    email = required_text(data, "email", "Email", 254).lower()
    if not EMAIL_PATTERN.match(email):
        raise ValidationError("Email must look like name@example.com.", "email")
    return email


def validate_password(data):
    password = data.get("password")
    if not isinstance(password, str) or not password:
        raise ValidationError("Password is required.", "password")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters.", "password"
        )
    return password


def validate_profile(data):
    """Validate the profile fields. Timezone is optional and only checked when present."""
    profile = {
        "sex": parse_choice(data, "sex", "Sex", SEXES),
        "age": parse_int(data, "age", "Age", 13, 120),
        "weight_lb": parse_number(data, "weight_lb", "Weight", 50, 1000),
        "height_in": parse_number(data, "height_in", "Height", 20, 108),
        "goal": parse_choice(data, "goal", "Goal", GOALS),
    }
    if _raw(data, "timezone") is not None:
        profile["timezone"] = parse_timezone(data)
    return profile


def validate_dish(data):
    return {
        "name": required_text(data, "name", "Dish name", 80),
        "basis": parse_choice(data, "basis", "Basis", DISH_BASES),
        "carbs_per_unit": parse_number(data, "carbs_per_unit", "Carbs", 0, 1000),
        "protein_per_unit": parse_number(data, "protein_per_unit", "Protein", 0, 1000),
        "fat_per_unit": parse_number(data, "fat_per_unit", "Fat", 0, 1000),
    }


def validate_quantity(data, basis):
    """Quantity is in the dish's own unit. Pieces must be whole numbers."""
    if basis == "piece":
        return parse_int(data, "quantity", "Quantity", 1, 10000)
    quantity = parse_number(data, "quantity", "Quantity", 0, 10000)
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0.", "quantity")
    return quantity


def validate_meal(data, dish_basis):
    """Check the unit and quantity for a meal entry. Returns the quantity."""
    basis = _raw(data, "basis")
    if basis is None:
        raise ValidationError("Unit is required.", "basis")
    if basis != dish_basis:
        raise ValidationError(f"This dish is measured in {dish_basis}.", "basis")
    return validate_quantity(data, dish_basis)


TARGET_LABELS = {
    "calories_kcal": "Calories",
    "carbs_g": "Carbs",
    "protein_g": "Protein",
    "fat_g": "Fat",
    "water_ml": "Water",
}


def validate_targets(data):
    """Return only the target fields that were sent. Each must be 0 or more."""
    updates = {
        field: parse_number(data, field, label, 0, 100000)
        for field, label in TARGET_LABELS.items()
        if _raw(data, field) is not None
    }
    if not updates:
        raise ValidationError("Enter at least one target to save.")
    return updates


def validate_water(data):
    amount = parse_number(data, "amount_ml", "Water amount", 0, 5000)
    if amount <= 0:
        raise ValidationError("Water amount must be greater than 0 ml.", "amount_ml")
    return amount


def validate_date(value, field="date"):
    """Return the date string if it is a real YYYY-MM-DD date, otherwise raise."""
    if not isinstance(value, str) or not DATE_PATTERN.match(value):
        raise ValidationError("Date must use the format YYYY-MM-DD.", field)
    try:
        date.fromisoformat(value)
    except ValueError:
        raise ValidationError("Date must be a real calendar date.", field)
    return value
    return value
