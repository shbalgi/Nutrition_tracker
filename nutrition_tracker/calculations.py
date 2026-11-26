"""Pure calculation rules for targets, entry nutrition, gauges, and history. No database access."""
import calendar
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

NUTRIENTS = ("calories_kcal", "carbs_g", "protein_g", "fat_g", "water_ml")
ACTIVITY_FACTOR = 1.2
GOAL_KCAL_ADJUSTMENT = {"lose": -500, "maintain": 0, "gain": 500}
# Percent of calories from protein, carbs, and fat for each goal. Each goal adds to 100.
MACRO_SPLIT = {
    "lose": {"protein": 35, "carbs": 35, "fat": 30},
    "maintain": {"protein": 30, "carbs": 40, "fat": 30},
    "gain": {"protein": 25, "carbs": 45, "fat": 30},
}
WATER_ML_PER_KG = 35
WATER_ROUND_ML = 50
LB_TO_KG = 0.45359237
IN_TO_CM = 2.54


def maintenance_calories(sex, age, weight_lb, height_in):
    """Mifflin-St Jeor resting energy use multiplied by a light-activity factor."""
    kg = weight_lb * LB_TO_KG
    cm = height_in * IN_TO_CM
    offset = 5 if sex == "male" else -161
    bmr = 10 * kg + 6.25 * cm - 5 * age + offset
    return bmr * ACTIVITY_FACTOR


def calorie_target(maintenance, goal):
    return max(0, round(maintenance + GOAL_KCAL_ADJUSTMENT[goal]))


def macro_targets(calories, goal):
    split = MACRO_SPLIT[goal]
    return {
        "protein_g": round(calories * split["protein"] / 100 / 4),
        "carbs_g": round(calories * split["carbs"] / 100 / 4),
        "fat_g": round(calories * split["fat"] / 100 / 9),
    }


def water_target_ml(weight_lb):
    kg = weight_lb * LB_TO_KG
    return max(0, round(kg * WATER_ML_PER_KG / WATER_ROUND_ML) * WATER_ROUND_ML)


def calculate_targets(profile):
    """Return the five daily targets for a profile (a mapping with the User profile fields)."""
    maintenance = maintenance_calories(
        profile["sex"], profile["age"], profile["weight_lb"], profile["height_in"]
    )
    calories = calorie_target(maintenance, profile["goal"])
    return {
        "calories_kcal": calories,
        **macro_targets(calories, profile["goal"]),
        "water_ml": water_target_ml(profile["weight_lb"]),
    }


def entry_nutrition(carbs_per_unit, protein_per_unit, fat_per_unit, quantity):
    """Nutrition for one meal entry. Calories use 4 kcal per gram of carbs and protein, 9 for fat."""
    carbs = carbs_per_unit * quantity
    protein = protein_per_unit * quantity
    fat = fat_per_unit * quantity
    return {
        "calories_kcal": round(4 * carbs + 4 * protein + 9 * fat, 1),
        "carbs_g": round(carbs, 1),
        "protein_g": round(protein, 1),
        "fat_g": round(fat, 1),
    }


def local_date_for(tz_name, now_utc=None):
    now = now_utc or datetime.now(timezone.utc)
    return now.astimezone(ZoneInfo(tz_name)).date().isoformat()


def gauge(consumed, target):
    """Consumed versus target. The percentage is not capped; over 100% sets over_target."""
    consumed = round(consumed, 1)
    if not target:
        return {"consumed": consumed, "target": 0, "percent": 0, "over_target": False, "no_target": True}
    percent = round(consumed / target * 100)
    return {
        "consumed": consumed,
        "target": target,
        "percent": percent,
        "over_target": percent > 100,
        "no_target": False,
    }


def daily_totals(meals, water_logs):
    """Sum meal entries (rows with nutrition) and water logs (rows with amount_ml) for one day."""
    totals = {key: 0 for key in NUTRIENTS}
    for meal in meals:
        for key in ("calories_kcal", "carbs_g", "protein_g", "fat_g"):
            totals[key] += meal[key]
    for water in water_logs:
        totals["water_ml"] += water["amount_ml"]
    return {key: round(value, 1) for key, value in totals.items()}


def period_bounds(period, end_date):
    """Inclusive start and end dates of the month, calendar quarter, or year containing end_date."""
    year = end_date.year
    if period == "month":
        last = calendar.monthrange(year, end_date.month)[1]
        return date(year, end_date.month, 1), date(year, end_date.month, last)
    if period == "quarter":
        first_month = 3 * ((end_date.month - 1) // 3) + 1
        last_month = first_month + 2
        last = calendar.monthrange(year, last_month)[1]
        return date(year, first_month, 1), date(year, last_month, last)
    if period == "year":
        return date(year, 1, 1), date(year, 12, 31)
    raise ValueError(f"Unknown period: {period}")


def target_on(day_iso, snapshots, fallback):
    """Target in effect on a day: the latest snapshot on or before it, else the earliest snapshot, else fallback.

    snapshots: list of {"effective_date": iso, "values": {nutrient: target}}, sorted by effective_date.
    """
    if not snapshots:
        return fallback
    applicable = [s for s in snapshots if s["effective_date"] <= day_iso]
    return (applicable[-1] if applicable else snapshots[0])["values"]


def history_days(start, end, today, daily_rows, snapshots, fallback_targets):
    """One entry per calendar day in the period, with actual totals and the target in effect that day.

    Days with no logs are 0; days after today have null actuals (not yet happened).
    """
    logged = {row["local_date"]: row for row in daily_rows}
    days = []
    day = start
    while day <= end:
        iso = day.isoformat()
        if iso > today:
            actuals = {key: None for key in NUTRIENTS}
        else:
            row = logged.get(iso, {})
            actuals = {key: round(row.get(key, 0), 1) for key in NUTRIENTS}
        targets = target_on(iso, snapshots, fallback_targets)
        days.append({"date": iso, **actuals, "targets": {key: targets[key] for key in NUTRIENTS}})
        day += timedelta(days=1)
    return days
