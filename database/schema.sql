CREATE TABLE IF NOT EXISTS users (
    tg_id INTEGER PRIMARY KEY NOT NULL,
    type TEXT NOT NULL,
    last_use TEXT
);

CREATE TABLE IF NOT EXISTS subscriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('hotspot', 'pppoe')),
    username TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS midnight_speed_record (
    id INTEGER PRIMARY KEY,
    subscription_id INT UNIQUE,
    temp_user TEXT, -- {type: 'pppoe', username: 'test'}
    opened_at TEXT NOT NULL,
    original_profile TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users_log (
    id INTEGER PRIMARY KEY,
    user_id INT NOT NULL,
    data TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);