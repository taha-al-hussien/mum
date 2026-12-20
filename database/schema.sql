CREATE TABLE IF NOT EXISTS users (
    tg_id INTEGER PRIMARY KEY NOT NULL,
    type TEXT NOT NULL,
    promisions TEXT NOT NULL,
    last_seen TEXT
);

CREATE TABLE IF NOT EXISTS subscriptions (
    id INTEGER PRIMARY KEY,
    user_id INT NOT NULL,
    type TEXT NOT NULL,
    username TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS midnight_speed_record (
    id INTEGER PRIMARY KEY,
    subscriptions_id INT NOT NULL,  
    opened_at TEXT NOT NULL,
    original_profile TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users_log (
    id INTEGER PRIMARY KEY,
    user_id INT NOT NULL,
    data TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);