CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE
        CHECK (length(email) BETWEEN 3 AND 254 AND email = lower(email)),
    password_hash TEXT NOT NULL CHECK (length(password_hash) > 0),
    sex TEXT NOT NULL CHECK (sex IN ('female', 'male')),
    age INTEGER NOT NULL CHECK (age BETWEEN 13 AND 120),
    weight_lb REAL NOT NULL CHECK (weight_lb BETWEEN 50 AND 1000),
    height_in REAL NOT NULL CHECK (height_in BETWEEN 20 AND 108),
    goal TEXT NOT NULL CHECK (goal IN ('lose', 'maintain', 'gain')),
    timezone TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS targets (
    user_id INTEGER PRIMARY KEY REFERENCES users (id) ON DELETE CASCADE,
    calories_kcal REAL NOT NULL CHECK (calories_kcal >= 0),
    carbs_g REAL NOT NULL CHECK (carbs_g >= 0),
    protein_g REAL NOT NULL CHECK (protein_g >= 0),
    fat_g REAL NOT NULL CHECK (fat_g >= 0),
    water_ml REAL NOT NULL CHECK (water_ml >= 0),
    source TEXT NOT NULL CHECK (source IN ('calculated', 'manual')),
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS target_snapshots (
    user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    effective_date TEXT NOT NULL
        CHECK (length(effective_date) = 10 AND effective_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    calories_kcal REAL NOT NULL CHECK (calories_kcal >= 0),
    carbs_g REAL NOT NULL CHECK (carbs_g >= 0),
    protein_g REAL NOT NULL CHECK (protein_g >= 0),
    fat_g REAL NOT NULL CHECK (fat_g >= 0),
    water_ml REAL NOT NULL CHECK (water_ml >= 0),
    PRIMARY KEY (user_id, effective_date)
);

CREATE TABLE IF NOT EXISTS custom_dishes (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
    basis TEXT NOT NULL CHECK (basis IN ('gram', 'cup', 'piece')),
    carbs_per_unit REAL NOT NULL CHECK (carbs_per_unit BETWEEN 0 AND 1000),
    protein_per_unit REAL NOT NULL CHECK (protein_per_unit BETWEEN 0 AND 1000),
    fat_per_unit REAL NOT NULL CHECK (fat_per_unit BETWEEN 0 AND 1000),
    archived INTEGER NOT NULL DEFAULT 0 CHECK (archived IN (0, 1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_custom_dishes_user_archived
    ON custom_dishes (user_id, archived);

CREATE UNIQUE INDEX IF NOT EXISTS ux_custom_dishes_active_name
    ON custom_dishes (user_id, lower(name)) WHERE archived = 0;

CREATE TABLE IF NOT EXISTS meal_entries (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    local_date TEXT NOT NULL
        CHECK (length(local_date) = 10 AND local_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    logged_at TEXT NOT NULL,
    dish_ref TEXT NOT NULL,
    dish_name TEXT NOT NULL,
    basis TEXT NOT NULL CHECK (basis IN ('gram', 'cup', 'piece')),
    quantity REAL NOT NULL CHECK (quantity > 0 AND quantity <= 10000),
    carbs_per_unit REAL NOT NULL,
    protein_per_unit REAL NOT NULL,
    fat_per_unit REAL NOT NULL,
    calories_kcal REAL NOT NULL,
    carbs_g REAL NOT NULL,
    protein_g REAL NOT NULL,
    fat_g REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_meal_entries_user_date
    ON meal_entries (user_id, local_date);

CREATE TABLE IF NOT EXISTS water_logs (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    local_date TEXT NOT NULL
        CHECK (length(local_date) = 10 AND local_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    logged_at TEXT NOT NULL,
    amount_ml REAL NOT NULL CHECK (amount_ml > 0 AND amount_ml <= 5000)
);

CREATE INDEX IF NOT EXISTS ix_water_logs_user_date
    ON water_logs (user_id, local_date);
