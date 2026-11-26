"""API tests for dishes: starter list, custom CRUD, archive, and per-user isolation."""
TEST_PASSWORD = "correct-horse-battery"

OATMEAL = {
    "name": "Oatmeal",
    "basis": "cup",
    "carbs_per_unit": 27,
    "protein_per_unit": 5,
    "fat_per_unit": 3,
}


def test_list_includes_starter_dishes_with_boiled_egg(signed_in, client):
    dishes = client.get("/api/dishes").get_json()
    starters = [dish for dish in dishes if dish["source"] == "starter"]
    assert len(starters) >= 15
    egg = next(dish for dish in starters if dish["name"] == "Boiled Egg")
    assert (egg["basis"], egg["carbs_per_unit"], egg["protein_per_unit"]) == ("piece", 1, 6)


def test_add_custom_dish_then_edit_and_archive(signed_in, client):
    created = client.post("/api/dishes", json=OATMEAL)
    assert created.status_code == 201
    dish = created.get_json()
    assert dish["ref"] == f"custom:{dish['id']}"

    edited = client.put(f"/api/dishes/{dish['id']}", json={"protein_per_unit": 6})
    assert edited.status_code == 200
    assert edited.get_json()["protein_per_unit"] == 6
    assert edited.get_json()["name"] == "Oatmeal"

    assert client.delete(f"/api/dishes/{dish['id']}", json={}).status_code == 204
    names = [item["name"] for item in client.get("/api/dishes").get_json()]
    assert "Oatmeal" not in names


def test_duplicate_active_name_returns_409(signed_in, client):
    client.post("/api/dishes", json=OATMEAL)
    response = client.post("/api/dishes", json={**OATMEAL, "name": "oatmeal"})
    assert response.status_code == 409
    assert response.get_json()["field"] == "name"


def test_name_can_be_reused_after_archive(signed_in, client):
    dish_id = client.post("/api/dishes", json=OATMEAL).get_json()["id"]
    client.delete(f"/api/dishes/{dish_id}", json={})
    assert client.post("/api/dishes", json=OATMEAL).status_code == 201


def test_negative_carbs_returns_400_naming_field(signed_in, client):
    response = client.post("/api/dishes", json={**OATMEAL, "carbs_per_unit": -1})
    assert response.status_code == 400
    assert response.get_json()["field"] == "carbs_per_unit"


def test_other_users_dish_is_not_visible_or_editable(app, signed_in, client, make_user):
    dish_id = client.post("/api/dishes", json=OATMEAL).get_json()["id"]

    make_user(email="ben@example.com")
    other = app.test_client()
    other.post("/api/auth/login", json={"email": "ben@example.com", "password": TEST_PASSWORD})

    names = [item["name"] for item in other.get("/api/dishes").get_json()]
    assert "Oatmeal" not in names
    assert other.put(f"/api/dishes/{dish_id}", json={"name": "Hijacked"}).status_code == 404
    assert other.delete(f"/api/dishes/{dish_id}", json={}).status_code == 404

