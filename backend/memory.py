from datetime import datetime, timezone

from database import get_connection


def init_memory():
    """Create the table that stores long-term user preferences."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (user_id, key)
            )
        """)


def save_preference(user_id: str, key: str, value: str):
    """Insert a preference, or overwrite it if this user already has one."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO user_preferences (user_id, key, value, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, key)
            DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
        """, (user_id, key, value, now))


def load_preferences(user_id: str) -> dict:
    """Return all saved preferences for one user as {key: value}."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT key, value FROM user_preferences WHERE user_id = ?", (user_id,)
        ).fetchall()
    return {row["key"]: row["value"] for row in rows}


def format_preferences(prefs: dict) -> str:
    """Turn preferences into text for the system prompt."""
    if not prefs:
        return "No saved preferences yet."
    return "\n".join(f"- {key}: {value}" for key, value in prefs.items())