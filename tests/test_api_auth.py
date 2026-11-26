"""Sign-in, sign-out, and access control for the API and pages."""
from tests.conftest import TEST_PASSWORD


def test_login_with_correct_password_returns_ok(client, make_user):
    make_user()
    response = client.post(
        "/api/auth/login", json={"email": "ana@example.com", "password": TEST_PASSWORD}
    )
    assert response.status_code == 200


def test_wrong_password_and_unknown_email_share_one_message(client, make_user):
    make_user()
    wrong_password = client.post(
        "/api/auth/login", json={"email": "ana@example.com", "password": "not-the-password"}
    )
    unknown_email = client.post(
        "/api/auth/login", json={"email": "nobody@example.com", "password": TEST_PASSWORD}
    )
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.get_json()["error"] == unknown_email.get_json()["error"]


def test_api_requires_sign_in(client):
    response = client.get("/api/targets")
    assert response.status_code == 401


def test_page_redirects_to_login_when_signed_out(client):
    response = client.get("/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_form_encoded_write_is_rejected(client, make_user):
    make_user()
    response = client.post(
        "/api/auth/login",
        data={"email": "ana@example.com", "password": TEST_PASSWORD},
    )
    assert response.status_code == 415


def test_logout_ends_the_session(signed_in, client):
    assert client.post("/api/auth/logout", json={}).status_code == 204
    assert client.get("/").status_code == 302


def test_delete_account_requires_the_current_password(signed_in, client):
    response = client.delete("/api/account", json={"password": "not-the-password"})
    assert response.status_code == 401
    assert client.get("/api/targets").status_code == 200


def test_delete_account_leaves_other_users_data_alone(app, signed_in, client, make_user):
    make_user(email="bob@example.com")
    bob = app.test_client()
    bob.post("/api/auth/login", json={"email": "bob@example.com", "password": TEST_PASSWORD})
    bob.post(
        "/api/dishes",
        json={"name": "Bob Oats", "basis": "cup", "carbs_per_unit": 27,
              "protein_per_unit": 5, "fat_per_unit": 3},
    )

    assert client.delete("/api/account", json={"password": TEST_PASSWORD}).status_code == 204

    names = [dish["name"] for dish in bob.get("/api/dishes").get_json()]
    assert "Bob Oats" in names
    assert bob.get("/api/targets").status_code == 200


def test_delete_account_removes_sign_in(signed_in, client):
    assert client.delete("/api/account", json={"password": TEST_PASSWORD}).status_code == 204
    response = client.post(
        "/api/auth/login", json={"email": "ana@example.com", "password": TEST_PASSWORD}
    )
    assert response.status_code == 401
