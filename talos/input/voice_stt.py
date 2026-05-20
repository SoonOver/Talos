"""
Voice STT Input - Layer 1
=========================
Speech-to-text menggunakan Whisper (Fase 2).
Mengubah suara menjadi teks untuk input ke Talos.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class VoiceSTT:
    """
    Voice input menggunakan Whisper.
    Untuk Fase 2 - membutuhkan whisper.cpp atau faster-whisper.
    """
    
    def __init__(self):
        self.model = None
        self.is_available = False
        self._check_availability()
    
    def _check_availability(self):
        """Cek apakah whisper tersedia"""
        try:
            import whisper
            self.is_available = True
            logger.info("Whisper tersedia")
        except ImportError:
            try:
                import faster_whisper
                self.is_available = True
                logger.info("faster-whisper tersedia")
            except ImportError:
                logger.warning("Whisper tidak terinstall. Voice input tidak tersedia.")
                self.is_available = False
    
    def load_model(self, model_name: str = "tiny"):
        """Load model Whisper"""
        if not self.is_available:
            return False
        
        try:
            import whisper
            self.model = whisper.load_model(model_name)
            logger.info(f"Whisper model '{model_name}' loaded")
            return True
        except Exception as e:
            logger.error(f"Gagal load Whisper: {e}")
            return False
    
    def transcribe(self, audio_path: str = None, duration: int = 5) -> Optional[str]:
        """Transkripsi audio ke teks"""
        if not self.is_available:
            return None
        
        try:
            if audio_path:
                # Transkripsi dari file
                import whisper
                result = self.model.transcribe(audio_path)
                return result["text"].strip()
            else:
                # Rekam dari microphone
                import whisper
                logger.info(f"Merekam selama {duration} detik...")
                # TODO: Implementasi recording
                return None
        except Exception as e:
            logger.error(f"Transcribe error: {e}")
            return None
