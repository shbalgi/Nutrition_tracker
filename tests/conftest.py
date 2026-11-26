"""Shared fixtures: a fresh SQLite file per test and a helper that creates users directly."""
import pytest

from nutrition_tracker import create_app
from nutrition_tracker.auth import hash_password
from nutrition_tracker.db import get_db, utc_now_iso

TEST_PASSWORD = "correct-horse-battery"


@pytest.fixture
def app(tmp_path):
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "DB_PATH": str(tmp_path / "test.db"),
        }
    )
    yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def make_user(app):
    """Insert a user with calculated targets and return its id."""

    def _make(email="ana@example.com", password=TEST_PASSWORD, timezone="UTC"):
        with app.app_context():
            db = get_db()
            cursor = db.execute(
                """INSERT INTO users (email, password_hash, sex, age, weight_lb, height_in,
                       goal, timezone, created_at)
                   VALUES (?, ?, 'male', 30, 176.37, 70, 'maintain', ?, ?)""",
                (email, hash_password(password), timezone, utc_now_iso()),
            )
            user_id = cursor.lastrowid
            db.execute(
                """INSERT INTO targets (user_id, calories_kcal, carbs_g, protein_g, fat_g,
                       water_ml, source, updated_at)
                   VALUES (?, 2100, 260, 160, 70, 2500, 'calculated', ?)""",
                (user_id, utc_now_iso()),
            )
            db.commit()
            return user_id

    return _make


@pytest.fixture
def signed_in(client, make_user):
    """Create a user and sign the test client in as that user."""
    user_id = make_user()
    response = client.post(
        "/api/auth/login", json={"email": "ana@example.com", "password": TEST_PASSWORD}
    )
    assert response.status_code == 200
    return user_id
