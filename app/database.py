import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "media_review.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    username       TEXT NOT NULL UNIQUE,
    password_hash  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash  TEXT PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    expires_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS media (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    media_type    TEXT NOT NULL CHECK (media_type IN ('movie', 'web_show', 'song')),
    title         TEXT NOT NULL,
    release_year  INTEGER NOT NULL,
    genre         TEXT NOT NULL,
    UNIQUE (media_type, title, release_year)
);

CREATE TABLE IF NOT EXISTS reviews (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   INTEGER NOT NULL REFERENCES users(id),
    media_id  INTEGER NOT NULL REFERENCES media(id),
    rating    TEXT NOT NULL CHECK (rating IN ('perfection', 'go for it', 'timepass', 'skip')),
    comment   TEXT NOT NULL,
    UNIQUE (user_id, media_id)
);

CREATE TABLE IF NOT EXISTS favorites (
    user_id              INTEGER NOT NULL REFERENCES users(id),
    media_id             INTEGER NOT NULL REFERENCES media(id),
    last_seen_review_id  INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, media_id)
);
"""


def get_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=DB_PATH):
    conn = get_connection(db_path)
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript(SCHEMA)
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Database ready: {DB_PATH}")
