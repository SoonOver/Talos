"""
Core LLM Engine - Layer 3
=========================
Wrapper untuk llama-cpp-python dengan TinyLlama-1.1B Q4_K_M.
Menyediakan interface seragam untuk inferensi LLM.
"""

import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parents[2]


class LLMEngine:
    """
    Wrapper untuk llama-cpp-python.
    Load model GGUF dan menyediakan interface inferensi.
    """
    
    def __init__(
        self,
        model_path: str = None,
        n_ctx: int = 2048,
        n_threads: int = 4,
        max_tokens: int = 128,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ):
        self.model_path = model_path or os.environ.get(
            "TALOS_MODEL_PATH",
            str(BASE_DIR / "models" / "tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf")
        )
        self.n_ctx = n_ctx
        self.n_threads = n_threads
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.top_p = top_p
        self.llm = None
        self._load_model()
    
    def _load_model(self):
        """Load GGUF model"""
        if not os.path.exists(self.model_path):
            logger.warning(f"Model tidak ditemukan di {self.model_path}")
            logger.info("Menggunakan mode rule-based (tanpa LLM)")
            return
        
        try:
            from llama_cpp import Llama
            self.llm = Llama(
                model_path=self.model_path,
                n_ctx=self.n_ctx,
                n_threads=self.n_threads,
                n_batch=512,
                verbose=False
            )
            logger.info(f"Model loaded: {os.path.basename(self.model_path)}")
        except Exception as e:
            logger.error(f"Gagal load model: {e}")
            self.llm = None
    
    def generate(
        self,
        prompt: str,
        max_tokens: int = 128,
        temperature: float = 0.7,
        top_p: float = 0.9,
        stop: Optional[List[str]] = None,
        echo: bool = False
    ) -> Optional[str]:
        """Generate response dari LLM"""
        if not self.llm:
            return None
        
        try:
            output = self.llm(
                prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                stop=stop or ["\n\n", "User:", "Pertanyaan:"],
                echo=echo
            )
            response = output["choices"][0]["text"].strip()
            return response if response else None
        except Exception as e:
            logger.error(f"LLM inference error: {e}")
            return None
    
    def is_loaded(self) -> bool:
        """Cek apakah model sudah di-load"""
        return self.llm is not None
    
    def get_model_info(self) -> Dict[str, Any]:
        """Dapatkan info model"""
        return {
            "model_path": self.model_path,
            "loaded": self.is_loaded(),
            "n_ctx": self.n_ctx,
            "n_threads": self.n_threads,
            "model_name": os.path.basename(self.model_path) if self.model_path else "N/A"
        }
