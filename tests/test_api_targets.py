"""API tests for registration, targets, and profile changes."""
import pytest

REGISTER = {
    "email": "new.user@example.com",
    "password": "longenough1",
    "sex": "female",
    "age": 30,
    "weight_lb": 132.28,
    "height_in": 64.96,
    "goal": "lose",
    "timezone": "Asia/Kolkata",
}


def test_register_creates_calculated_targets_and_signs_in(client):
    response = client.post("/api/auth/register", json=REGISTER)
    assert response.status_code == 201

    targets = client.get("/api/targets").get_json()
    assert targets["source"] == "calculated"
    assert targets["calories_kcal"] == pytest.approx(1084, abs=2)


def test_register_rejects_bad_sex_with_field_name(client):
    response = client.post("/api/auth/register", json={**REGISTER, "sex": "other"})
    assert response.status_code == 400
    assert response.get_json()["field"] == "sex"


def test_register_rejects_duplicate_email(client):
    client.post("/api/auth/register", json=REGISTER)
    response = client.post("/api/auth/register", json=REGISTER)
    assert response.status_code == 409
    assert response.get_json()["field"] == "email"


def test_manual_target_edit_marks_source_manual(signed_in, client):
    response = client.put("/api/targets", json={"protein_g": 150})
    assert response.status_code == 200
    body = response.get_json()
    assert body["protein_g"] == 150
    assert body["source"] == "manual"


def test_low_calorie_target_is_flagged_but_still_saved(signed_in, client):
    response = client.put("/api/targets", json={"calories_kcal": 900})
    assert response.status_code == 200
    assert client.get("/api/targets").get_json()["low_calorie_warning"] is True


def test_empty_target_update_is_rejected(signed_in, client):
    response = client.put("/api/targets", json={})
    assert response.status_code == 400


def test_negative_target_is_rejected_with_field_name(signed_in, client):
    response = client.put("/api/targets", json={"carbs_g": -5})
    assert response.status_code == 400
    assert response.get_json()["field"] == "carbs_g"


def test_recalculate_restores_calculated_source(signed_in, client):
    client.put("/api/targets", json={"protein_g": 150})
    response = client.post("/api/targets/recalculate", json={})
    assert response.status_code == 200
    assert response.get_json()["source"] == "calculated"


def test_profile_change_recalculates_when_targets_are_calculated(signed_in, client):
    response = client.put(
        "/api/profile",
        json={"sex": "male", "age": 30, "weight_lb": 220, "height_in": 70, "goal": "maintain"},
    )
    body = response.get_json()
    assert response.status_code == 200
    assert body["needs_confirmation"] is False
    assert body["water_ml"] > 2500


def test_profile_change_keeps_manual_targets_and_asks_to_confirm(signed_in, client):
    client.put("/api/targets", json={"calories_kcal": 1800})
    response = client.put(
        "/api/profile",
        json={"sex": "male", "age": 30, "weight_lb": 220, "height_in": 70, "goal": "gain"},
    )
    body = response.get_json()
    assert body["needs_confirmation"] is True
    assert body["calories_kcal"] == 1800
