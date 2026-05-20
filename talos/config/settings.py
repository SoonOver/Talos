"""
Talos Configuration
===================
Konfigurasi global untuk Talos AI Assistant.
"""

import os
from pathlib import Path
from typing import Dict, Any


class Settings:
    """
    Settings untuk Talos.
    Mengelola konfigurasi dari environment variables dan defaults.
    """
    
    # Paths
    _BASE_DIR = Path(__file__).resolve().parents[2]
    MODEL_PATH = os.environ.get(
        "TALOS_MODEL_PATH",
        str(_BASE_DIR / "models" / "tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf")
    )
    DB_PATH = os.environ.get("TALOS_DB_PATH", str(_BASE_DIR / "talos_memory.db"))
    TEMPLATES_DIR = os.environ.get("TALOS_TEMPLATES_DIR", str(_BASE_DIR / "templates"))
    
    # LLM Settings
    LLM_N_CTX = int(os.environ.get("TALOS_N_CTX", "2048"))
    LLM_N_THREADS = int(os.environ.get("TALOS_N_THREADS", "4"))
    LLM_MAX_TOKENS = int(os.environ.get("TALOS_MAX_TOKENS", "128"))
    LLM_TEMPERATURE = float(os.environ.get("TALOS_TEMPERATURE", "0.7"))
    LLM_TOP_P = float(os.environ.get("TALOS_TOP_P", "0.9"))
    
    # Memory Settings
    SHORT_TERM_MAX = int(os.environ.get("TALOS_SHORT_TERM_MAX", "20"))
    CONTEXT_LIMIT = int(os.environ.get("TALOS_CONTEXT_LIMIT", "10"))
    
    # Server Settings
    SERVER_HOST = os.environ.get("TALOS_SERVER_HOST", "0.0.0.0")
    SERVER_PORT = int(os.environ.get("TALOS_SERVER_PORT", "5000"))
    
    # Feature Flags
    ENABLE_TTS = os.environ.get("TALOS_ENABLE_TTS", "false").lower() == "true"
    ENABLE_VOICE = os.environ.get("TALOS_ENABLE_VOICE", "false").lower() == "true"
    ENABLE_WEB = os.environ.get("TALOS_ENABLE_WEB", "false").lower() == "true"
    ENABLE_RICH = os.environ.get("TALOS_ENABLE_RICH", "true").lower() == "true"
    
    # Logging
    LOG_LEVEL = os.environ.get("TALOS_LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    
    @classmethod
    def as_dict(cls) -> Dict[str, Any]:
        """Dapatkan semua settings sebagai dictionary"""
        return {
            key: value for key, value in cls.__dict__.items()
            if not key.startswith("_") and not callable(value)
        }
