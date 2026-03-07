import json
import sqlite3
from .models import FileRecord


class BaselineStorage:
    def __init__(self, json_path="baseline.json", db_path="baseline.db"):
        self.json_path = json_path
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS baseline (
                    path TEXT PRIMARY KEY,
                    hash TEXT,
                    modified REAL,
                    size INTEGER
                )
            """)

    def save_to_json(self, records):
        data = [
            {
                "path": r.path,
                "hash": r.hash,
                "modified": r.modified_time,
                "size": r.size
            }
            for r in records
        ]

        with open(self.json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load_from_json(self):
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            return [
                FileRecord(
                    path=item["path"],
                    hash=item["hash"],
                    modified_time=item["modified"],
                    size=item["size"]
                )
                for item in data
            ]
        except FileNotFoundError:
            return []

    def save_to_db(self, records):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM baseline")

            for r in records:
                conn.execute(
                    "INSERT INTO baseline (path, hash, modified, size) VALUES (?, ?, ?, ?)",
                    (r.path, r.hash, r.modified_time, r.size)
                )

    def load_from_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT path, hash, modified, size FROM baseline")
            return [
                FileRecord(path, hash_value, modified, size)
                for path, hash_value, modified, size in cursor
            ]
