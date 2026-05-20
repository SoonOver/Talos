"""
Long-term Memory - Layer 4
==========================
Menyimpan data persisten menggunakan SQLite.
"""

import sqlite3
import logging
import os
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parents[2]


class LongTermMemory:
    """
    Long-term memory menggunakan SQLite.
    Menyimpan fakta, preferensi, riwayat, dan pengetahuan.
    """
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or os.environ.get("TALOS_DB_PATH", str(BASE_DIR / "talos_memory.db"))
        self._init_db()
    
    def _init_db(self):
        """Inisialisasi database SQLite"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS facts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE,
                    value TEXT,
                    category TEXT DEFAULT 'general',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE,
                    value TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    role TEXT,
                    content TEXT,
                    intent TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS knowledge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT,
                    content TEXT,
                    tags TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    content TEXT,
                    category TEXT DEFAULT 'general',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT,
                    remind_at TIMESTAMP,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Database init error: {e}")
    
    def _execute(self, query: str, params: tuple = ()) -> Optional[List[tuple]]:
        """Eksekusi query SQL"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            logger.error(f"Query error: {e}")
            return None
    
    def save_fact(self, key: str, value: str, category: str = "general"):
        self._execute(
            "INSERT OR REPLACE INTO facts (key, value, category, updated_at) VALUES (?, ?, ?, CURRENT_TIMESTAMP)",
            (key, value, category)
        )
    
    def get_fact(self, key: str) -> Optional[str]:
        results = self._execute("SELECT value FROM facts WHERE key = ?", (key,))
        return results[0]["value"] if results else None
    
    def save_preference(self, key: str, value: str):
        self._execute(
            "INSERT OR REPLACE INTO preferences (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (key, value)
        )
    
    def get_preference(self, key: str) -> Optional[str]:
        results = self._execute("SELECT value FROM preferences WHERE key = ?", (key,))
        return results[0]["value"] if results else None
    
    def save_conversation(self, session_id: str, role: str, content: str, intent: str = ""):
        self._execute(
            "INSERT INTO conversation_history (session_id, role, content, intent) VALUES (?, ?, ?, ?)",
            (session_id, role, content, intent)
        )
    
    def get_conversation_history(self, session_id: str, limit: int = 50) -> List[Dict]:
        results = self._execute(
            "SELECT * FROM conversation_history WHERE session_id = ? ORDER BY timestamp DESC LIMIT ?",
            (session_id, limit)
        )
        if results:
            return [dict(r) for r in reversed(results)]
        return []
    
    def save_note(self, title: str, content: str, category: str = "general"):
        self._execute(
            "INSERT INTO notes (title, content, category) VALUES (?, ?, ?)",
            (title, content, category)
        )
    
    def get_notes(self, category: Optional[str] = None) -> List[Dict]:
        if category:
            results = self._execute("SELECT * FROM notes WHERE category = ? ORDER BY updated_at DESC", (category,))
        else:
            results = self._execute("SELECT * FROM notes ORDER BY updated_at DESC")
        return [dict(r) for r in results] if results else []
    
    def get_stats(self) -> Dict:
        stats = {}
        for table in ["facts", "preferences", "conversation_history", "knowledge", "notes", "reminders"]:
            results = self._execute(f"SELECT COUNT(*) as count FROM {table}")
            if results:
                stats[table] = results[0]["count"]
        return stats
