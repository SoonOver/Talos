"""
CLI Input - Layer 1
===================
Command-line interface untuk Talos.
Menyediakan input text-based dengan fitur auto-complete dan history.
"""

import sys
import logging
from typing import Optional, List

logger = logging.getLogger(__name__)


class CLIInput:
    """
    CLI Input handler untuk Talos.
    Membaca input dari user via terminal.
    """
    
    def __init__(self, prompt: str = "Talos> "):
        self.prompt = prompt
        self.history: List[str] = []
        self.history_index = 0
    
    def get_input(self) -> Optional[str]:
        """Dapatkan input dari user"""
        try:
            user_input = input(self.prompt).strip()
            if user_input:
                self.history.append(user_input)
                self.history_index = len(self.history)
            return user_input if user_input else None
        except (EOFError, KeyboardInterrupt):
            return None
    
    def get_history(self) -> List[str]:
        """Dapatkan riwayat input"""
        return self.history
    
    def clear_history(self):
        """Kosongkan riwayat"""
        self.history = []
        self.history_index = 0
