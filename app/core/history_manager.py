import sqlite3
import json
import os
from datetime import datetime
from app.core.config import Config

class HistoryManager:
    def __init__(self):
        self.db_path = os.path.join(Config.DATA_DIR, "history.db")
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                topic TEXT,
                status TEXT,
                profile_name TEXT,
                url TEXT,
                details TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def add_entry(self, topic: str, profile_name: str, status: str, url: str = None, details: dict = None):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        details_json = json.dumps(details) if details else "{}"
        
        c.execute('''
            INSERT INTO posts (timestamp, topic, status, profile_name, url, details)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (timestamp, topic, status, profile_name, url, details_json))
        
        conn.commit()
        conn.close()
        print(f"[History] Logged: {topic} -> {status}")

    def get_history(self, limit=20):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('SELECT * FROM posts ORDER BY id DESC LIMIT ?', (limit,))
        rows = c.fetchall()
        conn.close()
        return [dict(row) for row in rows]
