import sqlite3


class SQLiteMonad:
    def __init__(self, db_path="pipeline_state.db"):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT)"
        )
        self.conn.commit()

    def set(self, key, value):
        self.conn.execute("REPLACE INTO state (key, value) VALUES (?, ?)", (key, value))
        self.conn.commit()

    def get(self, key):
        row = self.conn.execute(
            "SELECT value FROM state WHERE key=?", (key,)
        ).fetchone()
        return row[0] if row else None
