"""
Text-to-Speech Output - Talos v5.0
===================================
Dual-mode TTS: Browser Web Speech API + pyttsx3 fallback
"""

import logging
import threading
import json
import os
from typing import Optional

logger = logging.getLogger(__name__)


class TTSOutput:
    """
    Text-to-Speech output untuk Talos.
    Mode utama: Browser Web Speech API (via WebSocket/SSE)
    Fallback: pyttsx3 untuk CLI mode
    """

    def __init__(self):
        self.engine = None
        self.is_available = False
        self.rate = 180
        self.volume = 0.9
        self.voice_id = None
        self._init_engine()

    def _init_engine(self):
        """Inisialisasi TTS engine (fallback)"""
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.is_available = True
            self.engine.setProperty('rate', self.rate)
            self.engine.setProperty('volume', self.volume)

            # Pilih suara Indonesia jika ada
            voices = self.engine.getProperty('voices')
            for v in voices:
                if 'indonesia' in v.name.lower() or 'id' in v.id.lower():
                    self.engine.setProperty('voice', v.id)
                    self.voice_id = v.id
                    break

            logger.info("TTS engine initialized (pyttsx3 fallback)")
        except ImportError:
            logger.info("pyttsx3 tidak terinstall. Menggunakan browser TTS.")
        except Exception as e:
            logger.error(f"TTS init error: {e}")

    def speak(self, text: str):
        """Bacakan teks (untuk CLI mode)"""
        if not self.is_available or not self.engine:
            logger.info(f"[TTS Browser] {text[:50]}...")
            return

        try:
            # Jalankan di thread terpisah agar tidak blocking
            thread = threading.Thread(target=self._speak_sync, args=(text,), daemon=True)
            thread.start()
        except Exception as e:
            logger.error(f"TTS speak error: {e}")

    def _speak_sync(self, text: str):
        """Speak synchronously (dipanggil di thread terpisah)"""
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error(f"TTS speak sync error: {e}")

    def speak_async(self, text: str, callback: Optional[callable] = None):
        """Speak with callback when done"""
        def _with_callback():
            self._speak_sync(text)
            if callback:
                callback()

        thread = threading.Thread(target=_with_callback, daemon=True)
        thread.start()

    def set_rate(self, rate: int):
        """Atur kecepatan bicara (100-300)"""
        self.rate = max(100, min(300, rate))
        if self.engine:
            self.engine.setProperty('rate', self.rate)

    def set_volume(self, volume: float):
        """Atur volume (0.0 - 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        if self.engine:
            self.engine.setProperty('volume', self.volume)

    def set_voice(self, voice_name: str):
        """Atur suara"""
        if self.engine:
            voices = self.engine.getProperty('voices')
            for v in voices:
                if voice_name.lower() in v.name.lower():
                    self.engine.setProperty('voice', v.id)
                    self.voice_id = v.id
                    break

    def get_voices(self) -> list:
        """Dapatkan daftar suara yang tersedia"""
        if self.engine:
            try:
                return [(v.name, v.id) for v in self.engine.getProperty('voices')]
            except:
                pass
        return []

    def stop(self):
        """Hentikan bicara"""
        if self.engine:
            try:
                self.engine.stop()
            except:
                pass

    def get_status(self) -> dict:
        """Dapatkan status TTS"""
        return {
            "available": self.is_available,
            "engine": "pyttsx3" if self.engine else "browser_webspeech",
            "rate": self.rate,
            "volume": self.volume,
            "voice": self.voice_id
        }
