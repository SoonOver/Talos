"""
Memory Manager - Layer 4
========================
Mengelola short-term memory (conversation buffer) dan
long-term memory (SQLite) untuk Talos.
"""

import sqlite3
import json
import os
import logging
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parents[2]


class ShortTermMemory:
    """
    Short-term memory menggunakan rolling window buffer.
    Menyimpan N pesan terakhir dalam sesi percakapan.
    """
    
    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages
        self.messages: List[Dict[str, str]] = []
    
    def add(self, role: str, content: str):
        """Tambahkan pesan ke buffer"""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        # Rolling window
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
    
    def get_context(self, limit: int = 10) -> List[Dict[str, str]]:
        """Dapatkan konteks untuk LLM prompt"""
        recent = self.messages[-limit:] if len(self.messages) > limit else self.messages
        return [{"role": m["role"], "content": m["content"]} for m in recent]
    
    def get_all(self) -> List[Dict[str, str]]:
        """Dapatkan semua pesan"""
        return self.messages
    
    def clear(self):
        """Kosongkan buffer"""
        self.messages = []
    
    def count(self) -> int:
        """Hitung jumlah pesan"""
        return len(self.messages)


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
            
            # Tabel fakta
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
            
            # Tabel preferensi
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE,
                    value TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabel riwayat percakapan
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
            
            # Tabel pengetahuan
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS knowledge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT,
                    content TEXT,
                    tags TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabel catatan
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
            
            # Tabel pengingat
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
            logger.info(f"Database initialized: {self.db_path}")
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
    
    # === FAKTA ===
    def save_fact(self, key: str, value: str, category: str = "general"):
        """Simpan fakta"""
        self._execute(
            """INSERT OR REPLACE INTO facts (key, value, category, updated_at)
               VALUES (?, ?, ?, CURRENT_TIMESTAMP)""",
            (key, value, category)
        )
    
    def get_fact(self, key: str) -> Optional[str]:
        """Dapatkan fakta berdasarkan key"""
        results = self._execute("SELECT value FROM facts WHERE key = ?", (key,))
        if results:
            return results[0]["value"]
        return None
    
    def get_all_facts(self) -> List[Dict]:
        """Dapatkan semua fakta"""
        results = self._execute("SELECT * FROM facts ORDER BY updated_at DESC")
        if results:
            return [dict(r) for r in results]
        return []
    
    def search_facts(self, query: str) -> List[Dict]:
        """Cari fakta"""
        results = self._execute(
            "SELECT * FROM facts WHERE key LIKE ? OR value LIKE ? OR category LIKE ?",
            (f"%{query}%", f"%{query}%", f"%{query}%")
        )
        if results:
            return [dict(r) for r in results]
        return []
    
    # === PREFERENSI ===
    def save_preference(self, key: str, value: str):
        """Simpan preferensi user"""
        self._execute(
            """INSERT OR REPLACE INTO preferences (key, value, updated_at)
               VALUES (?, ?, CURRENT_TIMESTAMP)""",
            (key, value)
        )
    
    def get_preference(self, key: str) -> Optional[str]:
        """Dapatkan preferensi"""
        results = self._execute("SELECT value FROM preferences WHERE key = ?", (key,))
        if results:
            return results[0]["value"]
        return None
    
    def get_all_preferences(self) -> List[Dict]:
        """Dapatkan semua preferensi"""
        results = self._execute("SELECT * FROM preferences ORDER BY updated_at DESC")
        if results:
            return [dict(r) for r in results]
        return []
    
    # === RIWAYAT PERCAKAPAN ===
    def save_conversation(self, session_id: str, role: str, content: str, intent: str = ""):
        """Simpan percakapan ke riwayat"""
        self._execute(
            "INSERT INTO conversation_history (session_id, role, content, intent) VALUES (?, ?, ?, ?)",
            (session_id, role, content, intent)
        )
    
    def get_conversation_history(self, session_id: str, limit: int = 50) -> List[Dict]:
        """Dapatkan riwayat percakapan"""
        results = self._execute(
            "SELECT * FROM conversation_history WHERE session_id = ? ORDER BY timestamp DESC LIMIT ?",
            (session_id, limit)
        )
        if results:
            return [dict(r) for r in reversed(results)]
        return []
    
    def search_conversations(self, query: str) -> List[Dict]:
        """Cari dalam riwayat percakapan"""
        results = self._execute(
            "SELECT * FROM conversation_history WHERE content LIKE ? ORDER BY timestamp DESC LIMIT 20",
            (f"%{query}%",)
        )
        if results:
            return [dict(r) for r in results]
        return []
    
    # === PENGETAHUAN ===
    def save_knowledge(self, topic: str, content: str, tags: str = ""):
        """Simpan pengetahuan baru"""
        self._execute(
            "INSERT INTO knowledge (topic, content, tags) VALUES (?, ?, ?)",
            (topic, content, tags)
        )
    
    def search_knowledge(self, query: str) -> List[Dict]:
        """Cari pengetahuan"""
        results = self._execute(
            "SELECT * FROM knowledge WHERE topic LIKE ? OR content LIKE ? OR tags LIKE ? LIMIT 10",
            (f"%{query}%", f"%{query}%", f"%{query}%")
        )
        if results:
            return [dict(r) for r in results]
        return []
    
    # === CATATAN ===
    def save_note(self, title: str, content: str, category: str = "general"):
        """Simpan catatan"""
        self._execute(
            "INSERT INTO notes (title, content, category) VALUES (?, ?, ?)",
            (title, content, category)
        )
    
    def get_notes(self, category: Optional[str] = None) -> List[Dict]:
        """Dapatkan catatan"""
        if category:
            results = self._execute(
                "SELECT * FROM notes WHERE category = ? ORDER BY updated_at DESC", (category,)
            )
        else:
            results = self._execute("SELECT * FROM notes ORDER BY updated_at DESC")
        if results:
            return [dict(r) for r in results]
        return []
    
    def delete_note(self, note_id: int):
        """Hapus catatan"""
        self._execute("DELETE FROM notes WHERE id = ?", (note_id,))
    
    # === PENGINGAT ===
    def save_reminder(self, text: str, remind_at: str):
        """Simpan pengingat"""
        self._execute(
            "INSERT INTO reminders (text, remind_at) VALUES (?, ?)",
            (text, remind_at)
        )
    
    def get_pending_reminders(self) -> List[Dict]:
        """Dapatkan pengingat yang pending"""
        results = self._execute(
            "SELECT * FROM reminders WHERE status = 'pending' AND remind_at <= CURRENT_TIMESTAMP"
        )
        if results:
            return [dict(r) for r in results]
        return []
    
    def mark_reminder_done(self, reminder_id: int):
        """Tandai pengingat selesai"""
        self._execute(
            "UPDATE reminders SET status = 'done' WHERE id = ?", (reminder_id,)
        )
    
    # === UTILITY ===
    def get_stats(self) -> Dict:
        """Dapatkan statistik database"""
        stats = {}
        tables = ["facts", "preferences", "conversation_history", "knowledge", "notes", "reminders"]
        for table in tables:
            results = self._execute(f"SELECT COUNT(*) as count FROM {table}")
            if results:
                stats[table] = results[0]["count"]
        return stats
