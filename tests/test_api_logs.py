"""Meal entries, water logs, and summaries through the JSON API."""
from nutrition_tracker.db import get_db
from tests.conftest import TEST_PASSWORD


def _add_egg(client, quantity=2):
    return client.post("/api/meals", json={
        "dish_ref": "starter:boiled-egg", "basis": "piece", "quantity": quantity, "date": "2026-03-10",
    })


def test_meal_nutrition_is_computed_from_dish_and_quantity(client, signed_in):
    response = _add_egg(client, quantity=2)
    assert response.status_code == 201
    meal = response.get_json()
    # Boiled Egg per piece: 1 g carbs, 6 g protein, 5 g fat, so 2 pieces give 146 kcal.
    assert meal["protein_g"] == 12
    assert meal["calories_kcal"] == 146


def test_editing_a_meal_recalculates_from_its_stored_values(client, signed_in):
    meal_id = _add_egg(client, quantity=1).get_json()["id"]
    response = client.put(f"/api/meals/{meal_id}", json={"quantity": 3})
    assert response.status_code == 200
    assert response.get_json()["protein_g"] == 18


def test_meal_with_wrong_unit_is_rejected(client, signed_in):
    response = client.post("/api/meals", json={
        "dish_ref": "starter:boiled-egg", "basis": "gram", "quantity": 100,
    })
    assert response.status_code == 400
    assert response.get_json()["field"] == "basis"


def test_daily_summary_compares_totals_with_targets(client, signed_in):
    _add_egg(client, quantity=2)
    client.post("/api/water", json={"amount_ml": 500, "date": "2026-03-10"})
    summary = client.get("/api/summary/daily?date=2026-03-10").get_json()
    assert summary["gauges"]["protein_g"]["consumed"] == 12
    assert summary["gauges"]["protein_g"]["target"] == 160
    assert summary["gauges"]["water_ml"]["consumed"] == 500


def test_history_returns_a_day_series_with_targets(client, signed_in):
    _add_egg(client, quantity=2)
    body = client.get("/api/summary/history?period=quarter&end_date=2026-03-10").get_json()
    assert body["start_date"] == "2026-01-01"
    assert body["end_date"] == "2026-03-31"
    assert len(body["days"]) == 90
    assert "targets" not in body
    march_10 = next(day for day in body["days"] if day["date"] == "2026-03-10")
    assert march_10["protein_g"] == 12
    assert march_10["targets"]["protein_g"] == 160
    assert set(march_10["targets"]) == {"calories_kcal", "carbs_g", "protein_g", "fat_g", "water_ml"}
    assert next(day for day in body["days"] if day["date"] == "2026-03-11")["protein_g"] == 0


def test_past_days_keep_the_target_that_was_in_effect_then(client, app, signed_in):
    with app.app_context():
        get_db().execute("UPDATE users SET created_at = '2026-03-01T00:00:00+00:00'")
        get_db().commit()
    response = client.put("/api/targets", json={"protein_g": 200})
    assert response.status_code == 200
    body = client.get("/api/summary/history?period=quarter&end_date=2026-03-10").get_json()
    assert next(day for day in body["days"] if day["date"] == "2026-03-05")["targets"]["protein_g"] == 160


def test_history_rejects_unknown_period(client, signed_in):
    response = client.get("/api/summary/history?period=week")
    assert response.status_code == 400
    assert response.get_json()["field"] == "period"


def test_another_user_cannot_change_or_delete_a_meal(client, make_user, signed_in):
    meal_id = _add_egg(client).get_json()["id"]
    client.post("/api/auth/logout")
    make_user("ben@example.com", TEST_PASSWORD)
    client.post("/api/auth/login", json={"email": "ben@example.com", "password": TEST_PASSWORD})
    assert client.put(f"/api/meals/{meal_id}", json={"quantity": 5}).status_code == 404
    assert client.delete(f"/api/meals/{meal_id}", json={}).status_code == 404
