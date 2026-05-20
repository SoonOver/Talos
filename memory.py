import json
import os
import sqlite3
import datetime
import re
import threading
from collections import deque, Counter
from typing import Optional, List, Dict, Any


class DBConnection:
    """Thread-safe SQLite connection pool"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._local = threading.local()
        self._lock = threading.Lock()

    def get_conn(self) -> sqlite3.Connection:
        conn = getattr(self._local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            self._local.conn = conn
        return conn

    def close(self):
        conn = getattr(self._local, "conn", None)
        if conn:
            conn.close()
            self._local.conn = None


class TalosMemory:
    def __init__(self, file_path=None, db_path=None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.file_path = file_path or os.environ.get("TALOS_MEMORY_PATH", os.path.join(base_dir, "user_memory.json"))
        self.db_path = db_path or os.environ.get("TALOS_DB_PATH", os.path.join(base_dir, "talos_memory.db"))
        self.data = self._load_memory()
        self._db = DBConnection(self.db_path)
        self._init_db()
        self.conversation_buffer = deque(maxlen=30)
        self.recalled_facts = set()
        self.interaction_analytics = {
            "hourly_activity": Counter(),
            "top_intents": Counter(),
            "daily_interactions": Counter(),
        }
        self._dirty = False
        self._save_count = 0

    def _init_db(self):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS conversations
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      timestamp TEXT, user_input TEXT, response TEXT,
                      topic TEXT, sentiment TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS facts
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      key TEXT UNIQUE, value TEXT, category TEXT,
                      confidence REAL DEFAULT 1.0,
                      created_at TEXT, updated_at TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS notes
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      title TEXT, content TEXT,
                      created_at TEXT, updated_at TEXT, tags TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS reminders
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      message TEXT, datetime TEXT,
                      is_done INTEGER DEFAULT 0, created_at TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS knowledge
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      topic TEXT, content TEXT, source TEXT, created_at TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS summaries
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      date TEXT UNIQUE, summary TEXT,
                      key_points TEXT, created_at TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS patterns
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      pattern_type TEXT, pattern_data TEXT,
                      frequency INTEGER DEFAULT 1, last_seen TEXT)''')
        conn.commit()

    def _load_memory(self):
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {
            "user_name": "User",
            "preferences": {
                "theme": "dark",
                "voice_speed": 170,
                "language": "id",
                "tts_enabled": True,
            },
            "short_term_context": [],
            "fact_base": {},
            "interaction_count": 0,
            "last_topics": [],
            "learning_progress": {
                "known_facts": 0,
                "conversations_analyzed": 0,
                "patterns_detected": 0,
            },
        }

    def save_memory(self):
        """Save JSON — throttled to avoid excessive disk I/O"""
        self._dirty = True
        self._save_count += 1
        # Only flush every 5 saves or on explicit request
        if self._save_count >= 5:
            self._flush_memory()

    def _flush_memory(self):
        if not self._dirty:
            return
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            self._dirty = False
            self._save_count = 0
        except IOError:
            pass

    def flush(self):
        """Force immediate save"""
        self._flush_memory()

    # ========== USER PROFILE ==========
    def set_user_name(self, name):
        self.data["user_name"] = name
        self.save_memory()

    def get_user_name(self):
        return self.data.get("user_name", "User")

    def update_preference(self, key, value):
        self.data["preferences"][key] = value
        self.save_memory()

    def get_preference(self, key, default=None):
        return self.data["preferences"].get(key, default)

    def get_all_preferences(self):
        return self.data.get("preferences", {})

    # ========== FACT MANAGEMENT ==========
    def add_fact(self, key, value, category="general", confidence=1.0):
        now = datetime.datetime.now().isoformat()
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "INSERT OR REPLACE INTO facts (key, value, category, confidence, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, COALESCE((SELECT created_at FROM facts WHERE key=?), ?), ?)",
            (key, value, category, confidence, key, now, now),
        )
        conn.commit()
        self.data["fact_base"][key] = value
        self.data["learning_progress"]["known_facts"] = len(self.data["fact_base"])
        self.save_memory()

    def get_fact(self, key):
        return self.data["fact_base"].get(key)

    def search_facts(self, query):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "SELECT key, value, category FROM facts WHERE key LIKE ? OR value LIKE ?",
            (f"%{query}%", f"%{query}%"),
        )
        return [{"key": r[0], "value": r[1], "category": r[2]} for r in c.fetchall()]

    def get_all_facts(self):
        return self.data["fact_base"]

    def get_facts_by_category(self, category):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute("SELECT key, value, category FROM facts WHERE category=?", (category,))
        return [{"key": r[0], "value": r[1], "category": r[2]} for r in c.fetchall()]

    # ========== CONVERSATION MANAGEMENT ==========
    def save_conversation(self, user_input, response, topic=None, sentiment=None):
        now = datetime.datetime.now().isoformat()
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "INSERT INTO conversations (timestamp, user_input, response, topic, sentiment) VALUES (?, ?, ?, ?, ?)",
            (now, user_input, response, topic, sentiment),
        )
        conn.commit()

        self.conversation_buffer.append({"user": user_input, "assistant": response, "topic": topic})
        self.data["interaction_count"] = self.data.get("interaction_count", 0) + 1

        # Track analytics
        hour = datetime.datetime.now().hour
        self.interaction_analytics["hourly_activity"][hour] += 1
        if topic:
            self.interaction_analytics["top_intents"][topic] += 1
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        self.interaction_analytics["daily_interactions"][today] += 1

        if topic and topic not in self.data.get("last_topics", []):
            topics = self.data.get("last_topics", [])
            topics.append(topic)
            self.data["last_topics"] = topics[-10:]

        self.data["learning_progress"]["conversations_analyzed"] = self.data["interaction_count"]
        self.save_memory()

    def get_recent_conversations(self, limit=5):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "SELECT user_input, response, topic, timestamp FROM conversations ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        return [
            {"user": r[0], "assistant": r[1], "topic": r[2], "timestamp": r[3]}
            for r in c.fetchall()
        ]

    def get_all_conversations(self):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM conversations")
        return c.fetchone()[0]

    def search_conversations(self, query):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "SELECT user_input, response, timestamp FROM conversations "
            "WHERE user_input LIKE ? OR response LIKE ? ORDER BY id DESC LIMIT 10",
            (f"%{query}%", f"%{query}%"),
        )
        return [{"user": r[0], "assistant": r[1], "timestamp": r[2]} for r in c.fetchall()]

    def get_conversation_summary(self):
        recent = self.get_recent_conversations(3)
        if not recent:
            return ""
        parts = []
        for conv in recent:
            parts.append(f"User: {conv['user'][:50]}... -> Talos: {conv['assistant'][:50]}...")
        return " | ".join(parts)

    def get_conversations_by_topic(self, topic, limit=10):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "SELECT user_input, response, timestamp FROM conversations WHERE topic=? ORDER BY id DESC LIMIT ?",
            (topic, limit),
        )
        return [{"user": r[0], "assistant": r[1], "timestamp": r[2]} for r in c.fetchall()]

    # ========== NOTES SYSTEM ==========
    def add_note(self, title, content="", tags=""):
        now = datetime.datetime.now().isoformat()
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "INSERT INTO notes (title, content, created_at, updated_at, tags) VALUES (?, ?, ?, ?, ?)",
            (title, content, now, now, tags),
        )
        conn.commit()
        return c.lastrowid

    def get_notes(self, tag=None):
        conn = self._db.get_conn()
        c = conn.cursor()
        if tag:
            c.execute(
                "SELECT id, title, content, created_at, tags FROM notes WHERE tags LIKE ? ORDER BY id DESC",
                (f"%{tag}%",),
            )
        else:
            c.execute("SELECT id, title, content, created_at, tags FROM notes ORDER BY id DESC")
        return [
            {"id": r[0], "title": r[1], "content": r[2], "created_at": r[3], "tags": r[4]}
            for r in c.fetchall()
        ]

    def get_all_notes(self):
        return self.get_notes()

    def update_note(self, note_id, title=None, content=None, tags=None):
        conn = self._db.get_conn()
        c = conn.cursor()
        now = datetime.datetime.now().isoformat()
        if title is not None:
            c.execute("UPDATE notes SET title=?, updated_at=? WHERE id=?", (title, now, note_id))
        if content is not None:
            c.execute("UPDATE notes SET content=?, updated_at=? WHERE id=?", (content, now, note_id))
        if tags is not None:
            c.execute("UPDATE notes SET tags=?, updated_at=? WHERE id=?", (tags, now, note_id))
        conn.commit()

    def delete_note(self, note_id):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM notes WHERE id=?", (note_id,))
        conn.commit()

    # ========== REMINDERS ==========
    def add_reminder(self, message, reminder_datetime):
        now = datetime.datetime.now().isoformat()
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "INSERT INTO reminders (message, datetime, created_at) VALUES (?, ?, ?)",
            (message, reminder_datetime, now),
        )
        conn.commit()
        return c.lastrowid

    def get_pending_reminders(self):
        now = datetime.datetime.now().isoformat()
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute("SELECT id, message, datetime FROM reminders WHERE is_done=0 AND datetime <= ?", (now,))
        return [{"id": r[0], "message": r[1], "datetime": r[2]} for r in c.fetchall()]

    def get_all_reminders(self):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute("SELECT id, message, datetime, is_done FROM reminders ORDER BY id DESC")
        return [{"id": r[0], "message": r[1], "datetime": r[2], "done": bool(r[3])} for r in c.fetchall()]

    def mark_reminder_done(self, reminder_id):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute("UPDATE reminders SET is_done=1 WHERE id=?", (reminder_id,))
        conn.commit()

    def delete_reminder(self, reminder_id):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM reminders WHERE id=?", (reminder_id,))
        conn.commit()

    # ========== KNOWLEDGE BASE ==========
    def add_knowledge(self, topic, content, source="user"):
        now = datetime.datetime.now().isoformat()
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "INSERT INTO knowledge (topic, content, source, created_at) VALUES (?, ?, ?, ?)",
            (topic, content, source, now),
        )
        conn.commit()

    def search_knowledge(self, query):
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "SELECT topic, content, source FROM knowledge WHERE topic LIKE ? OR content LIKE ? LIMIT 5",
            (f"%{query}%", f"%{query}%"),
        )
        return [{"topic": r[0], "content": r[1], "source": r[2]} for r in c.fetchall()]

    # ========== CONVERSATION SUMMARIZATION ==========
    def generate_daily_summary(self):
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "SELECT user_input, response, topic FROM conversations WHERE timestamp LIKE ? ORDER BY id",
            (f"{today}%",),
        )
        conversations = c.fetchall()
        if not conversations:
            return None

        topics = Counter()
        total = len(conversations)
        for conv in conversations:
            if conv[2]:
                topics[conv[2]] += 1

        top_topics = topics.most_common(3)
        summary = f"Hari ini ada {total} percakapan. "
        if top_topics:
            summary += f"Topik utama: {', '.join([f'{t[0]} ({t[1]}x)' for t in top_topics])}."

        key_points = [conv[0][:100] for conv in conversations[-5:]]

        now = datetime.datetime.now().isoformat()
        c.execute(
            "INSERT OR REPLACE INTO summaries (date, summary, key_points, created_at) VALUES (?, ?, ?, ?)",
            (today, summary, json.dumps(key_points), now),
        )
        conn.commit()

        return {"date": today, "summary": summary, "key_points": key_points}

    def get_summary(self, date=None):
        if not date:
            date = datetime.datetime.now().strftime("%Y-%m-%d")
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute("SELECT date, summary, key_points FROM summaries WHERE date=?", (date,))
        result = c.fetchone()
        if result:
            return {"date": result[0], "summary": result[1], "key_points": json.loads(result[2])}
        return None

    # ========== PATTERN LEARNING ==========
    def learn_pattern(self, pattern_type, pattern_data):
        now = datetime.datetime.now().isoformat()
        conn = self._db.get_conn()
        c = conn.cursor()
        c.execute(
            "SELECT id, frequency FROM patterns WHERE pattern_type=? AND pattern_data=?",
            (pattern_type, pattern_data),
        )
        existing = c.fetchone()
        if existing:
            c.execute("UPDATE patterns SET frequency=?, last_seen=? WHERE id=?", (existing[1] + 1, now, existing[0]))
        else:
            c.execute(
                "INSERT INTO patterns (pattern_type, pattern_data, frequency, last_seen) VALUES (?, ?, 1, ?)",
                (pattern_type, pattern_data, now),
            )
        conn.commit()
        self.data["learning_progress"]["patterns_detected"] += 1
        self.save_memory()

    def get_patterns(self, pattern_type=None, min_frequency=2):
        conn = self._db.get_conn()
        c = conn.cursor()
        if pattern_type:
            c.execute(
                "SELECT pattern_type, pattern_data, frequency FROM patterns "
                "WHERE pattern_type=? AND frequency>=? ORDER BY frequency DESC",
                (pattern_type, min_frequency),
            )
        else:
            c.execute(
                "SELECT pattern_type, pattern_data, frequency FROM patterns "
                "WHERE frequency>=? ORDER BY frequency DESC",
                (min_frequency,),
            )
        return [{"type": r[0], "data": r[1], "frequency": r[2]} for r in c.fetchall()]

    # ========== ANALYTICS ==========
    def get_analytics(self):
        return {
            "hourly_activity": dict(self.interaction_analytics["hourly_activity"]),
            "top_intents": dict(self.interaction_analytics["top_intents"].most_common(5)),
            "daily_interactions": dict(self.interaction_analytics["daily_interactions"]),
            "total_interactions": self.data.get("interaction_count", 0),
            "learning_progress": self.data.get("learning_progress", {}),
        }

    def get_peak_hours(self):
        if not self.interaction_analytics["hourly_activity"]:
            return []
        return self.interaction_analytics["hourly_activity"].most_common(3)

    # ========== CONTEXT GENERATION ==========
    def get_context_string(self):
        parts = [f"Nama pengguna adalah {self.get_user_name()}."]
        facts = self.data["fact_base"]
        if facts:
            fact_str = ", ".join(f"{k}: {v}" for k, v in facts.items())
            parts.append(f"Fakta tentang pengguna: {fact_str}.")
        summary = self.get_conversation_summary()
        if summary:
            parts.append(f"Percakapan terbaru: {summary}")
        count = self.data.get("interaction_count", 0)
        parts.append(f"Total interaksi: {count} kali.")
        topics = self.data.get("last_topics", [])
        if topics:
            parts.append(f"Topik yang sering dibahas: {', '.join(topics[-5:])}.")
        return " ".join(parts)

    def get_recent_context(self, limit=5):
        recent = self.get_recent_conversations(limit)
        if not recent:
            return ""
        lines = []
        for conv in recent:
            lines.append(f"User: {conv['user']}")
            lines.append(f"Talos: {conv['assistant']}")
        return "\n".join(lines)

    def extract_and_store_facts(self, user_input, response):
        """Ekstrak fakta dari percakapan secara otomatis"""
        lower = user_input.lower()

        # Deteksi nama
        for pattern in [
            r"(?:nama saya|panggil aku|namaku|saya) (\w+)",
            r"(?:aku|saya) (?:bernama|dipanggil) (\w+)",
        ]:
            match = re.search(pattern, lower)
            if match:
                self.set_user_name(match.group(1).capitalize())
                break

        # Deteksi hobi
        for pattern in [
            r"(?:hobi|suka|gemar) (?:saya|aku) (?:adalah|itu) (\w+)",
            r"(?:saya|aku) (?:suka|gemar) (\w+)",
        ]:
            match = re.search(pattern, lower)
            if match:
                self.add_fact("hobi", match.group(1), category="interest")
                break

        # Deteksi umur
        for pattern in [
            r"(?:umur|usia) (?:saya|aku) (\d+)",
            r"(?:saya|aku) (?:berumur|berusia) (\d+)",
        ]:
            match = re.search(pattern, lower)
            if match:
                self.add_fact("umur", match.group(1), category="personal")
                break

        # Deteksi pekerjaan
        for pattern in [
            r"(?:kerja|bekerja|pekerjaan) (?:saya|aku) (?:sebagai|di|adalah) (\w+)",
            r"(?:saya|aku) (?:seorang) (\w+)",
        ]:
            match = re.search(pattern, lower)
            if match:
                self.add_fact("pekerjaan", match.group(1), category="personal")
                break

        # Deteksi lokasi
        for pattern in [
            r"(?:tinggal|domisili|alamat) (?:saya|aku) (?:di|adalah) (\w+)",
            r"(?:saya|aku) (?:tinggal|berdomisili) (?:di|dari) (\w+)",
        ]:
            match = re.search(pattern, lower)
            if match:
                self.add_fact("lokasi", match.group(1), category="personal")
                break

    def get_stats(self):
        """Return memory statistics"""
        return {
            "facts": len(self.data.get("fact_base", {})),
            "preferences": len(self.data.get("preferences", {})),
            "conversation_history": self.data.get("interaction_count", 0),
            "notes": len(self.get_notes()),
        }
