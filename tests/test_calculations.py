"""Unit tests for target and nutrition calculations (pure functions, no database)."""
import pytest
from datetime import date

from nutrition_tracker.calculations import (
    calorie_target,
    calculate_targets,
    entry_nutrition,
    history_days,
    maintenance_calories,
    target_on,
)

MALE_PROFILE = {
    "sex": "male",
    "age": 30,
    "weight_lb": 176.37,
    "height_in": 70,
    "goal": "maintain",
}


def test_maintenance_calories_for_reference_male_is_about_2120():
    assert maintenance_calories("male", 30, 176.37, 70) == pytest.approx(2119.5, abs=1)


def test_lose_goal_is_500_kcal_below_maintenance():
    maintenance = maintenance_calories("male", 30, 176.37, 70)
    assert calorie_target(maintenance, "lose") == pytest.approx(maintenance - 500, abs=1)


def test_gain_goal_is_500_kcal_above_maintenance():
    maintenance = maintenance_calories("male", 30, 176.37, 70)
    assert calorie_target(maintenance, "gain") == pytest.approx(maintenance + 500, abs=1)


def test_calorie_target_never_goes_negative():
    assert calorie_target(300, "lose") == 0


def test_macro_grams_add_up_to_the_calorie_target():
    targets = calculate_targets({**MALE_PROFILE, "goal": "lose"})
    macro_kcal = targets["carbs_g"] * 4 + targets["protein_g"] * 4 + targets["fat_g"] * 9
    assert macro_kcal == pytest.approx(targets["calories_kcal"], abs=10)


def test_water_target_is_about_35_ml_per_kg_rounded_to_50():
    targets = calculate_targets(MALE_PROFILE)
    assert targets["water_ml"] == pytest.approx(2800, abs=50)
    assert targets["water_ml"] % 50 == 0


def test_history_days_has_every_day_with_zero_for_unlogged_and_none_after_today():
    logged = [{"local_date": "2026-03-02", "calories_kcal": 500, "carbs_g": 60, "protein_g": 20,
               "fat_g": 15, "water_ml": 750}]
    current = {"calories_kcal": 2000, "carbs_g": 250, "protein_g": 150, "fat_g": 60, "water_ml": 2500}
    days = history_days(date(2026, 3, 1), date(2026, 3, 3), "2026-03-02", logged, [], current)
    assert [day["date"] for day in days] == ["2026-03-01", "2026-03-02", "2026-03-03"]
    assert days[0]["calories_kcal"] == 0
    assert days[1]["water_ml"] == 750
    assert days[2]["calories_kcal"] is None
    assert days[2]["targets"]["protein_g"] == 150


def test_target_on_uses_the_snapshot_in_effect_that_day():
    old = {"calories_kcal": 2000, "carbs_g": 250, "protein_g": 150, "fat_g": 60, "water_ml": 2500}
    new = {**old, "protein_g": 200}
    snapshots = [
        {"effective_date": "2026-03-01", "values": old},
        {"effective_date": "2026-03-10", "values": new},
    ]
    assert target_on("2026-03-05", snapshots, new)["protein_g"] == 150
    assert target_on("2026-03-10", snapshots, old)["protein_g"] == 200
    assert target_on("2026-02-20", snapshots, new)["protein_g"] == 150
    assert target_on("2026-03-05", [], old) is old


def test_entry_nutrition_scales_per_unit_values_by_quantity():
    result = entry_nutrition(carbs_per_unit=10, protein_per_unit=5, fat_per_unit=2, quantity=3)
    assert result["carbs_g"] == 30
    assert result["protein_g"] == 15
    assert result["fat_g"] == 6
    assert result["calories_kcal"] == 234
