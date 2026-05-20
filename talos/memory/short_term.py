"""
Short-term Memory - Layer 4
===========================
Menyimpan konteks percakapan sementara dalam sesi.
"""

from typing import List, Dict
from datetime import datetime


class ShortTermMemory:
    """
    Short-term memory dengan rolling window buffer.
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
