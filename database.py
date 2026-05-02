import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "instance" / "vulnforge.db"


def get_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_db()
    conn.executescript(
        """
        DROP TABLE IF EXISTS users;
        DROP TABLE IF EXISTS comments;
        DROP TABLE IF EXISTS notes;

        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT
        );

        CREATE TABLE comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            FOREIGN KEY(owner_id) REFERENCES users(id)
        );

        INSERT INTO users (username, password, email) VALUES
            ('alice', 'rabbit123', 'alice@example.com'),
            ('bob',   'hunter2',   'bob@example.com'),
            ('admin', 'P@ssw0rd!nope', 'admin@example.com');

        INSERT INTO comments (author, body) VALUES
            ('alice', 'Welcome to the comment wall!'),
            ('bob',   'Anyone tried the SQLi challenge yet?');

        INSERT INTO notes (owner_id, title, body) VALUES
            (1, 'Alice grocery list', 'milk, eggs, carrots'),
            (2, 'Bob private',        'My password is hunter2 — do not share'),
            (3, 'Admin TODO',         'Rotate the API key. Current value: sk_live_DEADBEEF1234');
        """
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Initialized database at {DB_PATH}")
