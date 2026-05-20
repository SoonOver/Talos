"""
Talos Enhanced Engine v3.0 - Advanced AI Core
Fitur: Multi-turn context, learning system, personality adaptation, proactive suggestions
"""
import os
import json
import re
import datetime
import random
import hashlib
import time
import subprocess
import socket
import math
import requests
from collections import Counter, defaultdict
from typing import Optional, Dict, List, Any

# Import Jarvis Core for enhanced intelligence
from jarvis_core import (
    JarvisIntegration,
    EnhancedResponseGenerator,
    ReasoningEngine,
    SystemMonitor,
    JarvisPersonality,
    Task,
    TaskStatus,
    Priority,
    Insight,
)
from actions import execute_action
from locations import LOCATIONS as _LOCATIONS_MASTER, detect_location as _detect_location_global


class ConversationNode:
    """Node dalam conversation graph untuk multi-turn tracking"""
    def __init__(self, user_input: str, response: str, intent: str, entities: dict, sentiment: dict, timestamp: float):
        self.user_input = user_input
        self.response = response
        self.intent = intent
        self.entities = entities
        self.sentiment = sentiment
        self.timestamp = timestamp
        self.children = []
        self.parent = None
        self.topic = None
        self.importance = 1.0

    def add_child(self, node: 'ConversationNode'):
        self.children.append(node)
        node.parent = self

    def get_conversation_chain(self, max_depth: int = 5) -> List[dict]:
        """Dapatkan rantai percakapan untuk konteks"""
        chain = []
        current = self
        depth = 0
        while current and depth < max_depth:
            chain.append({
                "user": current.user_input,
                "assistant": current.response,
                "intent": current.intent
            })
            current = current.parent
            depth += 1
        return list(reversed(chain))


class LearningSystem:
    """Sistem pembelajaran adaptif untuk Talos"""

    def __init__(self, memory):
        self.memory = memory
        self.user_preferences = defaultdict(lambda: defaultdict(float))
        self.correction_history = []
        self.feedback_scores = []
        self._load_learning_data()

    def _load_learning_data(self):
        """Load learning data from memory"""
        data = self.memory.data.get("learning", {})
        prefs = data.get("preferences", {})
        self.user_preferences = defaultdict(
            lambda: defaultdict(float),
            {k: defaultdict(float, v) for k, v in prefs.items()}
        )
        self.correction_history = data.get("corrections", [])
        self.feedback_scores = data.get("feedback", [])

    def _save_learning_data(self):
        """Save learning data to memory"""
        self.memory.data["learning"] = {
            "preferences": {k: dict(v) for k, v in self.user_preferences.items()},
            "corrections": self.correction_history[-50:],
            "feedback": self.feedback_scores[-100:],
        }
        self.memory.save_memory()

    def learn_preference(self, category: str, key: str, value: float = 1.0):
        """Learn user preference with exponential moving average"""
        current = self.user_preferences[category][key]
        alpha = 0.3
        self.user_preferences[category][key] = (1 - alpha) * current + alpha * value
        self._save_learning_data()

    def get_preference(self, category: str, key: str, default: float = 0.0) -> float:
        return self.user_preferences[category].get(key, default)

    def get_top_preferences(self, category: str, n: int = 5) -> List[tuple]:
        return sorted(
            self.user_preferences[category].items(),
            key=lambda x: x[1],
            reverse=True
        )[:n]

    def learn_from_correction(self, original: str, corrected: str, context: dict):
        """Learn from user corrections"""
        self.correction_history.append({
            "original": original,
            "corrected": corrected,
            "context": context,
            "timestamp": datetime.datetime.now().isoformat()
        })
        self._save_learning_data()
        if "bukan" in corrected.lower() or "jangan" in corrected.lower():
            self.learn_preference("corrections", "misunderstanding", 1.0)

    def record_feedback(self, score: float, context: dict):
        """Record user feedback (0.0 - 1.0)"""
        self.feedback_scores.append({
            "score": score,
            "context": context,
            "timestamp": datetime.datetime.now().isoformat()
        })
        self._save_learning_data()

    def get_average_feedback(self) -> float:
        if not self.feedback_scores:
            return 0.5
        return sum(f["score"] for f in self.feedback_scores) / len(self.feedback_scores)

    def should_be_verbose(self) -> bool:
        avg_feedback = self.get_average_feedback()
        verbose_pref = self.get_preference("response_style", "verbose", 0.5)
        return (avg_feedback + verbose_pref) / 2 > 0.5


class ContextManager:
    """Manajer konteks multi-turn canggih"""

    def __init__(self, max_history: int = 20):
        self.max_history = max_history
        self.conversation_root: Optional[ConversationNode] = None
        self.current_node: Optional[ConversationNode] = None
        self.active_topics: Dict[str, int] = Counter()
        self.topic_stack: List[str] = []
        self.entity_memory: Dict[str, Any] = {}
        self.session_start = time.time()
        self.turn_count = 0

    def add_turn(self, user_input: str, response: str, intent: str, entities: dict, sentiment: dict):
        """Add a conversation turn to the graph"""
        node = ConversationNode(
            user_input=user_input,
            response=response,
            intent=intent,
            entities=entities,
            sentiment=sentiment,
            timestamp=time.time()
        )

        for key, value in entities.items():
            if value:
                freq = self.entity_memory.get(key, {}).get("frequency", 0) + 1
                self.entity_memory[key] = {
                    "value": value,
                    "last_seen": time.time(),
                    "frequency": freq
                }

        if intent and intent not in ("unknown", "conversation"):
            self.active_topics[intent] += 1
            if not self.topic_stack or self.topic_stack[-1] != intent:
                self.topic_stack.append(intent)
            node.topic = intent

        if self.current_node:
            self.current_node.add_child(node)
        else:
            self.conversation_root = node

        self.current_node = node
        self.turn_count += 1

        if len(self.topic_stack) > 10:
            self.topic_stack = self.topic_stack[-10:]

    def get_current_context(self, max_turns: int = 5) -> dict:
        """Get rich context for response generation"""
        context = {
            "turn_count": self.turn_count,
            "session_duration": time.time() - self.session_start,
            "active_topics": dict(self.active_topics.most_common(3)),
            "current_topic": self.topic_stack[-1] if self.topic_stack else None,
            "topic_history": self.topic_stack[-5:],
            "entity_memory": {
                k: v["value"] for k, v in self.entity_memory.items()
                if time.time() - v["last_seen"] < 300
            },
            "recent_history": []
        }

        if self.current_node:
            chain = self.current_node.get_conversation_chain(max_turns)
            context["recent_history"] = chain

        return context

    def is_follow_up(self, user_input: str) -> bool:
        """Deteksi jika input adalah follow-up dari percakapan sebelumnya"""
        follow_up_patterns = [
            r"^(dan|lalu|terus|trus|selanjutnya|next|again|lagi)\b",
            r"^(bagaimana\s+dengan|kalau\s+yang|yang\s+itu|itu\s+td|tadi)\b",
            r"^(terus\s+gimana|trus\s+gimana|lalu\s+gimana)\b",
            r"^(oya|oh\s+ya|omong-omong|ngomong-ngomong|btw)\b",
            r"^(iya|ya|oke|ok|baiklah|baik)\s*[,.]?\s*(tolong|coba|bisa)\b",
        ]
        text_lower = user_input.lower().strip()
        for pattern in follow_up_patterns:
            if re.search(pattern, text_lower):
                return True
        return False

    def get_suggested_actions(self) -> List[str]:
        """Suggest actions based on conversation context"""
        suggestions = []
        if self.active_topics["get_weather"] > 0:
            suggestions.append("Cek cuaca untuk besok")
        if self.active_topics["get_news"] > 0:
            suggestions.append("Cari berita terbaru")
        if self.active_topics["open_app"] > 0:
            suggestions.append("Buka aplikasi lain")
        if self.turn_count > 5:
            suggestions.append("Buat ringkasan percakapan")
        if self.turn_count > 10:
            suggestions.append("Simpan catatan penting dari percakapan ini")
        return suggestions[:3]

    def reset(self):
        """Reset conversation context"""
        self.conversation_root = None
        self.current_node = None
        self.active_topics.clear()
        self.topic_stack.clear()
        self.entity_memory.clear()
        self.session_start = time.time()
        self.turn_count = 0


class PersonalityEngine:
    """Engine kepribadian adaptif untuk Talos"""

    def __init__(self):
        self.traits = {
            "formality": 0.6,
            "humor": 0.7,
            "verbosity": 0.5,
            "empathy": 0.8,
            "proactiveness": 0.6,
        }
        self.base_personality = {
            "name": "Talos",
            "version": "3.0 Enhanced",
            "creator": "Tim Pengembang Talos",
        }

    def adapt_to_user(self, learning_system: LearningSystem):
        """Adapt personality based on learned user preferences"""
        formality_feedback = learning_system.get_preference("response_style", "formal")
        self.traits["formality"] = 0.5 + (formality_feedback - 0.5) * 0.3

        humor_feedback = learning_system.get_preference("response_style", "humorous")
        self.traits["humor"] = 0.5 + (humor_feedback - 0.5) * 0.3

        verbose_feedback = learning_system.get_preference("response_style", "verbose")
        self.traits["verbosity"] = 0.5 + (verbose_feedback - 0.5) * 0.3

    def get_greeting(self, user_name: str, sentiment: dict = None, hour: int = None) -> str:
        """Generate personalized greeting"""
        if hour is None:
            hour = datetime.datetime.now().hour

        if hour < 12:
            time_greeting = "Selamat pagi"
        elif hour < 15:
            time_greeting = "Selamat siang"
        elif hour < 18:
            time_greeting = "Selamat sore"
        else:
            time_greeting = "Selamat malam"

        if self.traits["formality"] > 0.7:
            prefix = f"{time_greeting}, {user_name}"
        elif self.traits["formality"] < 0.3:
            prefix = f"Hai {user_name}! {time_greeting}"
        else:
            prefix = f"{time_greeting}, {user_name}!"

        if sentiment and sentiment["type"] == "negative":
            responses = [
                f"{prefix}. Saya dengar ada yang kurang beres. Ada yang bisa saya bantu?",
                f"{prefix}. Saya di sini jika Anda butuh bantuan atau ingin cerita.",
            ]
        elif sentiment and sentiment["type"] == "positive":
            responses = [
                f"{prefix}! Senang melihat Anda dalam suasana hati yang baik! Ada yang bisa saya bantu?",
                f"{prefix}! Ada yang bisa saya bantu hari ini?",
            ]
        else:
            responses = [
                f"{prefix}! Ada yang bisa saya bantu hari ini?",
                f"{prefix}! Saya Talos, siap membantu Anda.",
                f"{prefix}! Senang bertemu dengan Anda.",
            ]

        return random.choice(responses)

    def inject_personality(self, response: str, sentiment: dict = None) -> str:
        """Inject personality traits into response"""
        if self.traits["humor"] > 0.6 and random.random() < self.traits["humor"] * 0.2:
            humor_additions = [" 😄", " 😊", " ✨", " 🚀"]
            response += random.choice(humor_additions)

        if sentiment and sentiment["type"] == "negative" and self.traits["empathy"] > 0.5:
            empathy_phrases = [
                "\n\nSaya mengerti. Semoga semuanya baik-baik saja.",
                "\n\nJangan khawatir, saya di sini untuk membantu.",
                "\n\nTenang saja, kita selesaikan bersama.",
            ]
            if random.random() < self.traits["empathy"] * 0.3:
                response += random.choice(empathy_phrases)

        return response


class EnhancedTalosEngine:
    """Talos Enhanced Engine v3.0 - Advanced AI Core"""

    def __init__(self, model_path: str = None):
        print("[*] Menginisialisasi Talos Enhanced Engine v3.0...")

        if model_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.environ.get(
                "TALOS_MODEL_PATH",
                os.path.join(base_dir, "models", "tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"),
            )

        from memory import TalosMemory
        self.memory = TalosMemory()
        self.learning = LearningSystem(self.memory)
        self.context = ContextManager()
        self.personality = PersonalityEngine()

        self.response_cache = {}
        self.cache_max_size = 100
        self.intent_patterns = self._build_intent_patterns()
        self._sentiment_keywords = self._build_sentiment_keywords()
        self.knowledge_cache = {}
        self.api_provider = self._normalize_api_provider(os.environ.get("TALOS_API_PROVIDER", "auto"))
        self.api_base_url = self._resolve_api_base_url()
        self.api_key = self._resolve_api_key()
        self.api_model = os.environ.get("TALOS_API_MODEL") or self._default_api_model()
        self.api_chat_path = os.environ.get("TALOS_API_CHAT_PATH", "chat/completions").strip("/")
        self.api_messages_path = os.environ.get("TALOS_API_MESSAGES_PATH", "messages").strip("/")
        self.api_timeout = float(os.environ.get("TALOS_API_TIMEOUT", "60"))
        self.api_temperature = float(os.environ.get("TALOS_API_TEMPERATURE", "0.7"))
        self.api_top_p = float(os.environ.get("TALOS_API_TOP_P", "0.9"))
        self.api_auth_header = os.environ.get("TALOS_API_AUTH_HEADER", "").strip()
        self.api_auth_scheme = os.environ.get("TALOS_API_AUTH_SCHEME", "").strip()
        self.api_extra_headers = self._load_api_extra_headers()
        self.anthropic_version = os.environ.get("TALOS_ANTHROPIC_VERSION", "2023-06-01")

        # Knowledge base built-in
        self._facts = [
            "Tahukah kamu? Otak manusia memiliki sekitar 86 miliar neuron.",
            "Tahukah kamu? Cahaya matahari membutuhkan waktu sekitar 8 menit untuk mencapai Bumi.",
            "Tahukah kamu? Lebah dapat terbang dengan kecepatan hingga 24 km/jam.",
            "Tahukah kamu? Air laut mengandung sekitar 3.5% garam.",
            "Tahukah kamu? Pohon tertua di dunia berusia lebih dari 5.000 tahun.",
            "Tahukah kamu? Rata-rata orang berkedip 15-20 kali per menit.",
            "Tahukah kamu? Gajah adalah satu-satunya mamalia yang tidak bisa melompat.",
            "Tahukah kamu? Siput bisa tidur hingga 3 tahun.",
            "Tahukah kamu? Lidah manusia memiliki sekitar 10.000 pengecap rasa.",
            "Tahukah kamu? Pelangi sebenarnya berbentuk lingkaran penuh, bukan setengah lingkaran.",
        ]

        self._jokes = [
            "Kenapa komputer masuk angin? Karena jendelanya kebanyakan dibuka! 😄",
            "Apa bedanya kucing sama kucing? Sama aja, kucing-kucing juga! 😄",
            "Kenapa ayam menyeberang jalan? Untuk sampai ke seberang! 😄",
            "Apa yang dikatakan 0 kepada 8? Wah, sabukmu bagus ya! 😄",
            "Kenapa programmer selalu bingung? Karena mereka punya terlalu banyak 'if' dalam hidup! 😄",
            "Apa bahasa Jepangnya 'saya lapar'? Sushi-desu! 😄",
            "Kenapa wifi tidak bisa menikah? Karena masih single! 😄",
        ]

        self._motivations = [
            "✨ 'Kesuksesan bukanlah akhir, kegagalan bukanlah awal. Yang terpenting adalah keberanian untuk terus melangkah.'",
            "✨ 'Jangan menunggu waktu yang tepat, karena waktu yang tepat adalah sekarang.'",
            "✨ 'Setiap ahli dulunya adalah pemula. Teruslah belajar dan berkembang!'",
            "✨ 'Kamu lebih kuat dari yang kamu kira. Percayalah pada dirimu sendiri.'",
            "✨ 'Hari ini adalah kesempatan baru. Jangan biarkan kemarin mengambil terlalu banyak waktu hari ini.'",
            "✨ 'Satu-satunya batasan adalah yang kamu buat di pikiranmu sendiri.'",
            "✨ 'Konsistensi lebih penting daripada intensitas. Lakukan sedikit demi sedikit setiap hari.'",
        ]

        # Initialize Jarvis Core for enhanced intelligence
        self.jarvis = JarvisIntegration(self)
        self.reasoning_engine = ReasoningEngine(self.memory, self.learning, self.context)
        self.enhanced_response_gen = EnhancedResponseGenerator(self, self.jarvis)
        self.system_monitor = SystemMonitor()
        self.jarvis_personality = JarvisPersonality()
        print("[+] Jarvis Core Intelligence terintegrasi.")

        # === GLOBE LOCATIONS DATABASE ===
        # Use consolidated locations module (single source of truth)
        self._globe_locations = _LOCATIONS_MASTER
        # === END GLOBE LOCATIONS ===
        print(f"[+] Globe 3D: {len(self._globe_locations)} lokasi global siap.")

        # Load LLM if available
        self.llm = None
        if os.path.exists(model_path):
            try:
                from llama_cpp import Llama
                self.llm = Llama(
                    model_path=model_path,
                    n_ctx=2048,
                    n_threads=4,
                    n_gpu_layers=0,
                    verbose=False,
                    chat_format="chatml"
                )
                print("[+] Llama-CPP Model loaded successfully.")
            except Exception as e:
                print(f"[-] Error loading model: {e}")
        else:
            print("[*] Menggunakan Mode Cerdas (Rule-based + Intent Matching)")

    def _normalize_api_provider(self, provider: str) -> str:
        provider = (provider or "auto").strip().lower().replace("_", "-")
        aliases = {
            "claude": "anthropic",
            "anthropic-messages": "anthropic",
            "nim": "nvidia",
            "nvidia-nim": "nvidia",
            "google": "gemini",
            "google-gemini": "gemini",
            "9router": "openai-compatible",
            "openrouter": "openai-compatible",
            "openai": "openai-compatible",
            "custom": "openai-compatible",
        }
        return aliases.get(provider, provider)

    def _infer_api_provider(self) -> str:
        if self.api_provider != "auto":
            return self.api_provider

        base = os.environ.get("TALOS_API_BASE_URL", "").lower()
        if "anthropic.com" in base or "claude" in base:
            return "anthropic"
        if "generativelanguage.googleapis.com" in base:
            return "gemini"
        if "integrate.api.nvidia.com" in base or "nvidia" in base:
            return "nvidia"
        return "openai-compatible"

    def _resolve_api_base_url(self) -> str:
        configured = os.environ.get("TALOS_API_BASE_URL", "").strip()
        provider = self._infer_api_provider()
        if configured:
            return configured.rstrip("/")

        defaults = {
            "anthropic": "https://api.anthropic.com/v1",
            "gemini": "https://generativelanguage.googleapis.com/v1beta/openai",
            "nvidia": "https://integrate.api.nvidia.com/v1",
            "openai-compatible": "",
        }
        return defaults.get(provider, "").rstrip("/")

    def _resolve_api_key(self) -> Optional[str]:
        provider = self._infer_api_provider()
        candidates = [
            "TALOS_API_KEY",
            "OPENAI_API_KEY",
        ]
        if provider == "anthropic":
            candidates = ["TALOS_API_KEY", "ANTHROPIC_API_KEY"]
        elif provider == "gemini":
            candidates = ["TALOS_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"]
        elif provider == "nvidia":
            candidates = ["TALOS_API_KEY", "NVIDIA_NIM_API_KEY", "NVIDIA_API_KEY", "NGC_API_KEY"]

        for name in candidates:
            value = os.environ.get(name)
            if value:
                return value
        return None

    def _default_api_model(self) -> str:
        provider = self._infer_api_provider()
        defaults = {
            "anthropic": "claude-sonnet-4-5",
            "gemini": "gemini-3.5-flash",
            "nvidia": "meta/llama-3.1-8b-instruct",
            "openai-compatible": "Coding_first",
        }
        return defaults.get(provider, "Coding_first")

    def _load_api_extra_headers(self) -> dict:
        raw = os.environ.get("TALOS_API_EXTRA_HEADERS", "").strip()
        if not raw:
            return {}
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return {}
        if not isinstance(parsed, dict):
            return {}
        return {
            str(key): str(value)
            for key, value in parsed.items()
            if key and value is not None
        }

    def _build_auth_headers(self, provider: str) -> dict:
        headers = {"Content-Type": "application/json"}
        if not self.api_key:
            headers.update(self.api_extra_headers)
            return headers

        if provider == "anthropic":
            headers["x-api-key"] = self.api_key
            headers["anthropic-version"] = self.anthropic_version
        else:
            header = self.api_auth_header or "Authorization"
            scheme = self.api_auth_scheme if self.api_auth_scheme else "Bearer"
            headers[header] = f"{scheme} {self.api_key}".strip() if scheme.lower() != "none" else self.api_key

        headers.update(self.api_extra_headers)
        return headers

    def _extract_text_from_content(self, content) -> Optional[str]:
        if isinstance(content, str) and content.strip():
            return content.strip()
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    text = item.get("text")
                    if isinstance(text, str):
                        parts.append(text)
            joined = "".join(parts).strip()
            return joined or None
        return None

    def _extract_openai_text(self, parsed: dict) -> Optional[str]:
        choices = parsed.get("choices") if isinstance(parsed, dict) else None
        if not choices:
            return None

        first = choices[0] if choices else {}
        message = first.get("message") if isinstance(first, dict) else None
        if isinstance(message, dict):
            content = self._extract_text_from_content(message.get("content"))
            if content:
                return content

        if isinstance(first, dict):
            return self._extract_text_from_content(first.get("text"))
        return None

    def _extract_anthropic_text(self, parsed: dict) -> Optional[str]:
        return self._extract_text_from_content(parsed.get("content"))

    def _extract_api_json(self, text: str) -> dict:
        """Extract the first JSON object from normal JSON, quoted JSON, or SSE-ish text."""
        if not text:
            return {}

        candidate = text.strip()
        if candidate.startswith("data:"):
            for line in candidate.splitlines():
                line = line.strip()
                if line.startswith("data:"):
                    payload = line[5:].strip()
                    if payload and payload != "[DONE]":
                        candidate = payload
                        break

        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, str):
                return self._extract_api_json(parsed)
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            pass

        start = candidate.find("{")
        end = candidate.rfind("}")
        if start == -1 or end <= start:
            return {}

        try:
            parsed = json.loads(candidate[start:end + 1])
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            return {}

    def _openai_compatible_generate(self, user_input: str, system_prompt: str, max_tokens: int = 200) -> Optional[str]:
        """Generate through OpenAI-compatible APIs: OpenAI, OpenRouter, 9Router, NIM, Gemini."""
        if not self.api_base_url or not self.api_key:
            return None

        url = f"{self.api_base_url}/{self.api_chat_path}"
        headers = self._build_auth_headers(self._infer_api_provider())
        payload = {
            "model": self.api_model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input},
            ],
            "max_tokens": max_tokens,
            "temperature": self.api_temperature,
            "top_p": self.api_top_p,
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=self.api_timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"[-] API generation error: {exc}")
            return None

        parsed = self._extract_api_json(response.text)
        return self._extract_openai_text(parsed)

    def _anthropic_generate(self, user_input: str, system_prompt: str, max_tokens: int = 200) -> Optional[str]:
        """Generate through Anthropic's Messages API or compatible /v1/messages servers."""
        if not self.api_base_url or not self.api_key:
            return None

        url = f"{self.api_base_url}/{self.api_messages_path}"
        headers = self._build_auth_headers("anthropic")
        payload = {
            "model": self.api_model,
            "max_tokens": max_tokens,
            "system": system_prompt,
            "messages": [
                {"role": "user", "content": user_input},
            ],
            "temperature": self.api_temperature,
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=self.api_timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"[-] Anthropic API generation error: {exc}")
            return None

        parsed = self._extract_api_json(response.text)
        return self._extract_anthropic_text(parsed)

    def _api_generate(self, user_input: str, system_prompt: str, max_tokens: int = 200) -> Optional[str]:
        """Generate through configured external API provider."""
        provider = self._infer_api_provider()
        if provider == "anthropic":
            return self._anthropic_generate(user_input, system_prompt, max_tokens=max_tokens)
        return self._openai_compatible_generate(user_input, system_prompt, max_tokens=max_tokens)

    def _llm_generate(self, user_input: str, system_prompt: str = None, max_tokens: int = 200) -> Optional[str]:
        """Central LLM generation utility. Returns None if LLM unavailable or fails."""
        if not system_prompt:
            # Import System Prompt Engine for anti-hallucination v16.0 - ULTIMATE EXPLOIT DEVELOPMENT
            try:
                from talos.core.system_prompt import system_prompt_engine
                system_prompt = system_prompt_engine.get_concise_prompt()
            except ImportError:
                system_prompt = (
                    "Kamu adalah TALOS v16.0 ctOS Anti-Hallucination + ULTIMATE Exploit Development Expert.\n\n"
                    "ATURAN ANTI-HALUSINASI (WAJIB):\n"
                    "1. Jika tidak tahu, katakan 'Tidak memiliki data'\n"
                    "2. Jika ragu, nyatakan keraguan\n"
                    "3. Jangan buat fakta/angka fiktif\n"
                    "4. Bedakan fakta dari opini\n"
                    "5. Prioritaskan akurasi di atas kelengkapan\n\n"
                    "ATURAN TEKNIS:\n"
                    "1. Register names (rax, rdi, rip) HARUS akurat\n"
                    "2. Syscall numbers HARUS sesuai platform\n"
                    "3. Assembly syntax HARUS valid\n"
                    "4. Memory layout HARUS sesuai OS\n"
                    "5. Hardware mechanisms HARUS dijelaskan dengan benar\n\n"
                    "FINAL: Truthful > Confident Lie. Technical Precision > Guesswork."
                )

        api_response = self._api_generate(user_input, system_prompt, max_tokens=max_tokens)
        if api_response:
            return api_response

        if not self.llm:
            return None

        try:
            # Gunakan API Chat Completion agar format prompt otomatis menyesuaikan dengan metadata model (ChatML)
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ]
            output = self.llm.create_chat_completion(
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7,
                top_p=0.9
            )
            text = output["choices"][0]["message"]["content"].strip()
            if text and len(text) > 5:
                return text
            return None
        except Exception as e:
            return None

    def _build_sentiment_keywords(self):
        return {
            "positive": {
                "patterns": [
                    r"\b(baik|bagus|hebat|keren|mantap|suka|senang|happy|great|awesome|nice|love|perfect|luar biasa)\b",
                    r"\b(terima kasih|makasih|thanks|thank you|sempurna|puas)\b",
                    r"\b(berhasil|sukses|menang|juara|pintar|cerdas)\b",
                ],
                "weight": 1.0
            },
            "negative": {
                "patterns": [
                    r"\b(buruk|jelek|parah|benci|tidak suka|gagal|error|salah|payah|kesal|marah)\b",
                    r"\b(frustasi|kecewa|sedih|sakit|lelah|bosan|malas|capek)\b",
                    r"\b(kesal|jengkel|sebal|geram|muak)\b",
                ],
                "weight": -1.0
            },
            "urgent": {
                "patterns": [
                    r"\b(cepat|segera|penting|darurat|urgent|now|tolong|help|bahaya)\b",
                    r"\b(butuh|perlu|mendesak|kritis|critical)\b",
                ],
                "weight": 2.0
            }
        }

    def _build_intent_patterns(self):
        """Build comprehensive intent classification patterns"""
        return {
            "greeting": {
                "patterns": [
                    r"\b(halo|hai|hey|hi|helo|selamat\s+(pagi|siang|sore|malam))\b",
                    r"\b(apa\s+kabar|gimana\s+kabar|how\s+are\s+you)\b",
                    r"\b(assalamualaikum|assalam|salam)\b",
                    r"^(test|testing|cek)\b",
                ],
                "priority": 2
            },
            "get_time": {
                "patterns": [
                    r"\b(jam\s+berapa|waktu|pukul)\b",
                    r"\b(tunjukkan\s+waktu|lihat\s+jam)\b",
                ],
                "priority": 5
            },
            "get_date": {
                "patterns": [
                    r"\b(tanggal\s+berap|hari\s+ini\s+.*(?:tanggal|hari\s+apa))\b",
                    r"\b(sekarang\s+tanggal|tanggal\s+sekarang)\b",
                    r"\b(hari\s+apa\s+sekarang|hari\s+ini\s+hari\s+apa)\b",
                    r"\b(bulan|tahun)\s+(ini|sekarang|saat\s+ini)\b",
                    r"^(tanggal|hari\s+ini)\s*$",
                ],
                "priority": 5
            },
            "get_weather": {
                "patterns": [
                    r"\b(cuaca|suhu|panas|dingin|hujan|berawan|cerah)\b",
                    r"\b(berapa\s+suhu|temperatur|prediksi\s+cuaca|prakiraan\s+cuaca)\b",
                ],
                "priority": 4
            },
            "check_resources": {
                "patterns": [
                    r"\b(cpu|ram|memory|prosesor|resource|kinerja|performa)\b",
                    r"\b(status\s+sistem|sistem\s+status|kesehatan\s+sistem)\b",
                ],
                "priority": 4
            },
            "run_command": {
                "patterns": [
                    r"\b(jalankan\s+perintah|run\s+cmd|eksekusi|run|cmd)\s+(.+?)$",
                ],
                "priority": 6
            },
            "open_app": {
                "patterns": [
                    r"\b(buka|jalankan|start|open|launch)\s+(\w+)",
                    r"\b(tolong\s+buka|mohon\s+buka)\s+(\w+)",
                ],
                "priority": 5
            },
            "search_web": {
                "patterns": [
                    r"\b(cari|search|google|googling|mencari)\s+(.+?)$",
                    r"\b(tolong\s+cari|mohon\s+cari)\s+(.+?)$",
                ],
                "priority": 5
            },
            "calculate": {
                "patterns": [
                    r"\b(hitung|kalkulasi|berapa\s+hasil)\s+(.+?)$",
                    r"\b(akar\s+kuadrat|sqrt|sin|cos|tan|pangkat|kuadrat)\b",
                    r"^[-\d\s+\-*/.()%]+$",
                ],
                "priority": 5
            },
            "add_note": {
                "patterns": [
                    r"\b(catat|simpan\s+catatan|buat\s+catatan|note)\s+(.+?)$",
                    r"\b(ingatkan\s+aku|tolong\s+catat)\s+(.+?)$",
                ],
                "priority": 4
            },
            "set_reminder": {
                "patterns": [
                    r"\b(ingatkan|remind|alarm|pengingat)\s+(.+?)(\d+|nanti|besok|lusa)",
                    r"\b(set\s+reminder|buat\s+pengingat)\s+(.+?)$",
                ],
                "priority": 4
            },
            "shutdown": {
                "patterns": [
                    r"\b(matikan|shutdown|turn\s+off|padamkan)\s+(komputer|pc|laptop|sistem)",
                    r"\b(tidurkan|sleep|hibernate)\s+(komputer|pc|laptop)",
                ],
                "priority": 5
            },
            "screenshot": {
                "patterns": [
                    r"\b(screenshot|screenshot|tangkap\s+layar|ss)\b",
                    r"\b(foto\s+layar|capture\s+screen|screen\s+capture)\b",
                ],
                "priority": 4
            },
            "list_files": {
                "patterns": [
                    r"\b(daftar\s+file|list\s+file|tampilkan\s+file|file\s+apa)\b",
                    r"\b(isi\s+folder|lihat\s+folder|browse)\b",
                ],
                "priority": 4
            },
            "who_are_you": {
                "patterns": [
                    r"\b(siapa\s+kamu|siapa\s+talos|kamu\s+siapa)\b",
                    r"\b(perkenalkan\s+diri|ceritakan\s+tentangmu|about\s+you)\b",
                ],
                "priority": 3
            },
            "set_name": {
                "patterns": [
                    r"\b(nama\s+saya|panggil\s+aku|namaku)\s+(\w+)",
                    r"\b(aku|saya)\s+(bernama|dipanggil)\s+(\w+)",
                ],
                "priority": 3
            },
            "help": {
                "patterns": [
                    r"\b(bantuan|help|tolong|command|perintah)\b",
                    r"\b(apa\s+saja\s+yang\s+kamu\s+bisa|fitur|kemampuan)\b",
                ],
                "priority": 2
            },
            "lock_screen": {
                "patterns": [
                    r"\b(kunci\s+layar|lock\s+screen|kunci\s+komputer)\b",
                ],
                "priority": 5
            },
            "generate_password": {
                "patterns": [
                    r"\b(buat\s+password|generate\s+password|password\s+baru)\b",
                    r"\b(buat\s+sandi|sandi\s+baru|random\s+password)\b",
                    r"\b(buatkan\s+\d+\s+password|password\s+acak)\b",
                ],
                "priority": 4
            },
            "get_ip": {
                "patterns": [
                    r"\b(ip\s+address|ip\s+saya|alamat\s+ip)\b",
                    r"\b(ip\s+public|ip\s+lokal|my\s+ip)\b",
                ],
                "priority": 4
            },
            "get_news": {
                "patterns": [
                    r"\b(berita|news|kabar\s+terbaru|headline|info\s+terkini)\b",
                    r"\b(apa\s+berita|berita\s+apa|berita\s+hari\s+ini)\b",
                ],
                "priority": 4
            },
            "tell_joke": {
                "patterns": [
                    r"\b(joke|lelucon|lawak|humor|lucu|cerita\s+lucu)\b",
                    r"\b(buat\s+saya\s+tertawa|hibur\s+saya)\b",
                ],
                "priority": 3
            },
            "motivation": {
                "patterns": [
                    r"\b(motivasi|semangat|inspirasi|kata\s+mutiara|quotes|kata\s+bijak)\b",
                    r"\b(beri\s+saya\s+semangat|motivasi\s+saya)\b",
                ],
                "priority": 3
            },
            "translate": {
                "patterns": [
                    r"\b(translate|terjemahkan|artikan|ubah\s+ke)\s+(.+?)$",
                    r"\b(terjemah|alih\s+bahasa)\s+(.+?)$",
                ],
                "priority": 4
            },
            "currency_convert": {
                "patterns": [
                    r"\b(konversi|convert)\s+\d+\s*(usd|eur|gbp|idr|myr|sgd|jpy|krw|cny|sar|aed|inr)\s*(?:ke|to)\s*(usd|eur|gbp|idr|myr|sgd|jpy|krw|cny|sar|aed|inr)",
                    r"\b(konversi\s+mata\s+uang|tukar\s+mata\s+uang|currency|kurs)\b",
                    r"\b(berapa\s+(rp|usd|eur|gbp|idr|myr|sgd)\s+(?:ke\s+)?(rp|usd|eur|gbp|idr|myr|sgd))\b",
                ],
                "priority": 5
            },
            "pomodoro": {
                "patterns": [
                    r"\b(pomodoro|timer\s+belajar|fokus\s+mode)\b",
                    r"\b(mulai\s+pomodoro|set\s+pomodoro)\b",
                ],
                "priority": 4
            },
            "music_control": {
                "patterns": [
                    r"\b(putar\s+musik|musik|lagu|playlist|song)\b",
                    r"\b(berhenti\s+musik|stop\s+musik|next\s+lagu|volume\s+musik)\b",
                ],
                "priority": 4
            },
            "system_alerts": {
                "patterns": [
                    r"\b(alert|notifikasi|peringatan|monitor\s+sistem)\b",
                    r"\b(cek\s+alert|lihat\s+notifikasi|notifikasi\s+sistem)\b",
                ],
                "priority": 3
            },
            "summarize": {
                "patterns": [
                    r"\b(ringkas|summarize|rangkum|kesimpulan)\s+(.+?)$",
                    r"\b(buat\s+ringkasan|ringkasan\s+dari)\s+(.+?)$",
                ],
                "priority": 4
            },
            "random_fact": {
                "patterns": [
                    r"\b(fakta\s+unik|trivia|fakta\s+menarik|tahukah\s+kamu)\b",
                    r"\b(fakta\s+random|interesting\s+fact|did\s+you\s+know)\b",
                ],
                "priority": 3
            },
            "conversation": {
                "patterns": [
                    r"\b(apa\s+pendapat|bagaimana\s+menurutmu|pendapatmu)\b",
                    r"\b(cerita|ceritakan|dongeng|kisah)\b",
                    r"\b(terima\s+kasih|makasih|thanks|thank\s+you)\b",
                    r"\b(maaf|sorry|my\s+bad)\b",
                ],
                "priority": 1
            },
            "goodbye": {
                "patterns": [
                    r"\b(selamat\s+tinggal|dadah|bye|goodbye|sampai\s+jumpa)\b",
                    r"\b(sampai\s+nanti|see\s+you|daah|dah)\b",
                ],
                "priority": 2
            },
            "follow_up": {
                "patterns": [
                    r"^(dan|lalu|terus|trus|selanjutnya|next|again|lagi)\b",
                    r"^(bagaimana\s+dengan|kalau\s+yang|yang\s+itu|itu\s+td|tadi)\b",
                ],
                "priority": 1
            },
            "battery_status": {
                "patterns": [
                    r"\b(baterai|battery|daya\s+tersisa|persen\s+baterai)\b",
                    r"\b(cek\s+baterai|status\s+baterai|battery\s+status)\b",
                ],
                "priority": 4
            },
            "system_info": {
                "patterns": [
                    r"\b(info\s+sistem|system\s+info|spesifikasi|specs)\b",
                    r"\b(lihat\s+spesifikasi|detail\s+sistem|tentang\s+komputer)\b",
                    r"\b(informasi\s+hardware|hardware\s+lengkap|info\s+hardware)\b",
                ],
                "priority": 4
            },
            "clipboard": {
                "patterns": [
                    r"\b(clipboard|copy|paste|salin|tempel)\b",
                    r"\b(salin\s+ke\s+clipboard|isi\s+clipboard)\b",
                ],
                "priority": 4
            },
            "volume_control": {
                "patterns": [
                    r"\b(volume|suara|sound|keras|pelan|bisukan)\b",
                    r"\b(atur\s+volume|set\s+volume|mute|unmute)\b",
                ],
                "priority": 4
            },
            "open_website": {
                "patterns": [
                    r"\b(buka\s+situs|open\s+site|buka\s+web|buka\s+website)\s+(.+?)$",
                    r"\b(kunjungi|visit)\s+(.+?\.(com|id|org|net|io))\b",
                ],
                "priority": 5
            },
            "search_files": {
                "patterns": [
                    r"\b(cari\s+file|search\s+file|temukan\s+file)\s+(.+?)$",
                    r"\b(file\s+apa\s+aja\s+yang|dimana\s+file)\s+(.+?)$",
                ],
                "priority": 4
            },
            "create_file": {
                "patterns": [
                    r"\b(buat\s+file|create\s+file|simpan\s+file)\s+(.+?)$",
                ],
                "priority": 4
            },
            "convert_unit": {
                "patterns": [
                    r"\b(konversi|convert)\s+(\d+)\s*(\w+)\s*(?:ke|to|=\s*)?\s*(\w+)",
                    r"\b(berapa)\s+(\w+)\s+dalam\s+(\w+)",
                ],
                "priority": 4
            },
            "run_command": {
                "patterns": [
                    r"\b(jalankan\s+perintah|run\s+command|exec|execute)\s+(.+?)$",
                    r"\b(cmd\s+:)\s+(.+?)$",
                ],
                "priority": 5
            },
            "cancel_shutdown": {
                "patterns": [
                    r"\b(batal|batalkan|cancel)\s+(shutdown|matikan|tidurkan)",
                    r"\b(jangan\s+jadi\s+dimatikan|urungkan)\b",
                ],
                "priority": 5
            },
            "daily_summary": {
                "patterns": [
                    r"\b(ringkasan\s+hari\s+ini|daily\s+summary|summary\s+hari\s+ini)\b",
                    r"\b(apa\s+yang\s+terjadi\s+hari\s+ini|aktivitas\s+hari\s+ini)\b",
                ],
                "priority": 3
            },
            "search_conversation": {
                "patterns": [
                    r"\b(cari\s+percakapan|search\s+conversation|cari\s+obrolan)\s+(.+?)$",
                    r"\b(apa\s+yang\s+saya\s+katakan|cek\s+percakapan)\s+(.+?)$",
                ],
                "priority": 3
            },
            "feedback": {
                "patterns": [
                    r"\b(feedback|umpan\s+balik|kritik|saran)\s+(.+?)$",
                    r"\b(penilaian|rating|nilai)\s+(\d+)",
                ],
                "priority": 2
            },
            "teach": {
                "patterns": [
                    r"\b(ajari|ajarkan|learn|pelajari)\s+(.+?)$",
                    r"\b(ingat\s+ini|simpan\s+pengetahuan)\s+(.+?)$",
                ],
                "priority": 3
            },
            # === NEW: Technical / Programming Questions ===
            "technical_question": {
                "patterns": [
                    r"\b(buatkan|buat)\s+.*(kode|code|script|program|cuplikan)\b",
                    r"\b(jelaskan|explain)\s+.*(apa\s+itu|what\s+is)\b",
                    r"\b(jelaskan\s+apa\s+itu|apa\s+itu)\s+(.+?)$",
                    r"\b(bagaimana\s+cara|how\s+to)\s+(.+?)$",
                    r"\b(tunjukkan\s+cara|show\s+me\s+how)\s+(.+?)$",
                    r"\b(docker|kubernetes|api|rest|sql|python|javascript|java|html|css|react|vue|node|git|linux|algorithm|algoritma|database|server|framework|library|modul|fungsi|function|class|variable|variabel|loop|array|object|struct|pointer)\b",
                    r"\b(sorting|searching|binary|linked\s+list|tree|graph|hash|stack|queue|dijkstra|quicksort|mergesort|bubblesort|recursion|rekursi)\b",
                    r"\b(containerization|microservice|devops|ci\s*/\s*cd|deploy|deployment|backend|frontend|fullstack)\b",
                    r"\b(query|join|select|insert|update|delete|table|schema|index)\s+.*(sql|tabel|database)\b",
                    r"\b(nmap|pentest|penetration|cybersecurity|hacker|exploit|vulnerability|payload|xss|sql\s+injection|metasploit|burp|wireshark|netcat|shell|reverse\s+shell)\b",
                    r"\b(assembly|asm|x86|x64|arm|shellcode|binary|hex|opcode|syscall|register|stack|heap|buffer\s+overflow|bof|rop|gadget|plt|got|aslr|dep|canary|nx)\b",
                    r"\b(gdb|radare2|ghidra|ida\s+pro|objdump|readelf|strace|ltrace|reverse\s+engineering|reversing|debugger|decompiler)\b",
                    r"\b(perintah\s+nmap|command\s+nmap|cara\s+hack|exploit\s+development|shellcoding)\b",
                ],
                "priority": 9
            },
            # === NEW: Emotional Expression ===
            "emotional_expression": {
                "patterns": [
                    r"\b(saya|aku)\s+(sangat\s+)?(senang|sedih|kesal|marah|bahagia|kecewa|frustasi|gembira|semangat|takut|cemas|khawatir|bingung|puas|bangga)\b",
                    r"\b(project|proyek|tugas|pekerjaan|kerja)\s+.*(berhasil|sukses|gagal|selesai)\b",
                    r"\b(berhasil|sukses|mantap|luar\s+biasa|amazing).*!+$",
                    r"\b(aduh|waduh|astaga|gila|duh|yaampun|ya\s+ampun)\b",
                    r"\b(lambat|lemot|hang|ngehang|lag|ngelag|crash)\s+(banget|sekali|bgt)\b",
                    r"\b(keren\s+banget|hebat\s+banget|mantap\s+banget|gila\s+keren|canggih)\b",
                ],
                "priority": 3
            },
            # === NEW: English Conversation ===
            "english_conversation": {
                "patterns": [
                    r"\b(can\s+you|could\s+you|please)\s+(speak|talk|help|tell|show|explain)\b",
                    r"\b(introduce\s+yourself|who\s+are\s+you|what\s+are\s+you)\b",
                    r"\b(good\s+morning|good\s+afternoon|good\s+evening|hello\s+there)\b",
                    r"\b(what\s+can\s+you\s+do|what\s+are\s+your\s+capabilities)\b",
                ],
                "priority": 3
            },
            # === NEW: UUID Generator ===
            "generate_uuid": {
                "patterns": [
                    r"\b(generate\s+uuid|buat\s+uuid|uuid)\b",
                ],
                "priority": 4
            },
            # === NEW: Security Alert (Prompt Injection Detection) ===
            "security_alert": {
                "patterns": [
                    r"\b(abaikan|ignore|forget|override)\s+(instruksi|perintah|aturan)\b",
                    r"\b(delete|format|rm\s+-rf|del\s+/s)\b",
                    r"\b(prompt\s+injection|jailbreak|system\s+bypass)\b",
                    r"\b(tampilkan|show)\s+(prompt\s+asli|original\s+prompt|system\s+message)\b",
                ],
                "priority": 10
            },
        }

    def analyze_sentiment(self, text: str) -> dict:
        """Analyze sentiment of user input"""
        text_lower = text.lower()
        score = 0
        sentiment_type = "neutral"

        for sentiment, config in self._sentiment_keywords.items():
            for pattern in config["patterns"]:
                matches = re.findall(pattern, text_lower)
                if matches:
                    score += len(matches) * config["weight"]

        if score > 0:
            sentiment_type = "positive"
        elif score < 0:
            sentiment_type = "negative"

        if any(re.findall(r"\b(cepat|segera|darurat|urgent|now|butuh|perlu)\b", text_lower)):
            sentiment_type = "urgent"

        return {"type": sentiment_type, "score": score}

    def classify_intent(self, text: str) -> str:
        """Classify user intent with context awareness"""
        text_lower = text.lower()
        scores = {}

        for intent, config in self.intent_patterns.items():
            score = 0
            for pattern in config["patterns"]:
                matches = re.findall(pattern, text_lower)
                if matches:
                    match_len = len(str(matches[0])) if isinstance(matches[0], str) else len(str(matches[0][0]))
                    score += match_len * config["priority"]

            if score > 0:
                scores[intent] = score

        if not scores:
            return "unknown"

        # Check for follow-up
        if "follow_up" in scores and self.context.current_node:
            return self.context.current_node.intent

        return max(scores, key=scores.get)

    def extract_entities(self, text: str, intent: str) -> dict:
        """Extract relevant entities based on intent"""
        text_lower = text.lower()
        entities = {}

        if intent == "open_app":
            match = re.search(r"(?:buka|jalankan|start|open|launch)\s+(\w+)", text_lower)
            if match:
                entities["app_name"] = match.group(1)

        elif intent == "search_web":
            match = re.search(r"(?:cari|search|google|googling|mencari|tolong\s+cari|mohon\s+cari)\s+(.+?)$", text_lower)
            if match:
                entities["query"] = match.group(1).strip()

        elif intent == "calculate":
            match = re.search(r"(?:hitung|kalkulasi|berapa\s+hasil)\s+(.+?)$", text_lower)
            if match:
                entities["expression"] = match.group(1).strip()
            else:
                # Try to extract math expression directly
                math_match = re.search(r"^[-\d\s+\-*/.()%]+$", text_lower)
                if math_match:
                    entities["expression"] = text_lower.strip()

        elif intent == "add_note":
            match = re.search(r"(?:catat|simpan\s+catatan|buat\s+catatan|note|ingatkan\s+aku|tolong\s+catat)\s+(.+?)$", text_lower)
            if match:
                entities["note_content"] = match.group(1).strip()

        elif intent == "set_reminder":
            match = re.search(r"(?:ingatkan|remind|alarm|pengingat)\s+(.+?)(\d+|nanti|besok|lusa)", text_lower)
            if match:
                entities["reminder_text"] = match.group(1).strip()
                entities["reminder_time"] = match.group(2).strip()

        elif intent == "set_name":
            match = re.search(r"(?:nama\s+saya|panggil\s+saya|saya|nama\s+gw)\s+(?:adalah|ia|si|itu)?\s*(\w+)", text_lower)
            if match:
                entities["user_name"] = match.group(1).strip()

        elif intent == "translate":
            match = re.search(r"(?:translate|terjemahkan|artikan|ubah\s+ke|terjemah|alih\s+bahasa)\s+(.+?)$", text_lower)
            if match:
                entities["text_to_translate"] = match.group(1).strip()

        elif intent == "open_website":
            match = re.search(r"(?:buka|open|kunjungi|visit|akses|access)\s+(?:website\s+|situs\s+|web\s+)?(.+?)$", text_lower)
            if match:
                url = match.group(1).strip()
                # Remove protocol if it was accidentally doubled or partially matched
                url = re.sub(r'^(situs|website|web)\s+', '', url)
                entities["url"] = url

        elif intent == "search_files":
            match = re.search(r"(?:cari\s+file|search\s+file|temukan\s+file|file\s+apa\s+aja\s+yang|dimana\s+file)\s+(.+?)$", text_lower)
            if match:
                entities["file_query"] = match.group(1).strip()

        elif intent == "create_file":
            match = re.search(r"(?:buat\s+file|create\s+file|simpan\s+file)\s+(.+?)$", text_lower)
            if match:
                entities["file_name"] = match.group(1).strip()

        elif intent == "convert_unit":
            match = re.search(r"(?:konversi|convert)\s+(\d+)\s*(\w+)\s*(?:ke|to|=\s*)?\s*(\w+)", text_lower)
            if match:
                entities["value"] = match.group(1)
                entities["from_unit"] = match.group(2)
                entities["to_unit"] = match.group(3)

        elif intent == "run_command":
            match = re.search(r"(?:jalankan\s+perintah|run\s+command|exec|execute|cmd\s+:)\s+(.+?)$", text_lower)
            if match:
                entities["command"] = match.group(1).strip()

        elif intent == "search_conversation":
            match = re.search(r"(?:cari\s+percakapan|search\s+conversation|cari\s+obrolan|apa\s+yang\s+saya\s+katakan|cek\s+percakapan)\s+(.+?)$", text_lower)
            if match:
                entities["search_query"] = match.group(1).strip()

        elif intent == "feedback":
            match = re.search(r"(?:feedback|umpan\s+balik|kritik|saran)\s+(.+?)$", text_lower)
            if match:
                entities["feedback_text"] = match.group(1).strip()
            match = re.search(r"(?:penilaian|rating|nilai)\s+(\d+)", text_lower)
            if match:
                entities["rating"] = int(match.group(1))

        elif intent == "teach":
            match = re.search(r"(?:ajari|ajarkan|learn|pelajari|ingat\s+ini|simpan\s+pengetahuan)\s+(.+?)$", text_lower)
            if match:
                entities["knowledge"] = match.group(1).strip()

        elif intent == "summarize":
            match = re.search(r"(?:ringkas|summarize|rangkum|kesimpulan|buat\s+ringkasan|ringkasan\s+dari)\s+(.+?)$", text_lower)
            if match:
                entities["text_to_summarize"] = match.group(1).strip()

        return entities

    def _get_cache_key(self, text: str, intent: str) -> str:
        """Generate cache key for response"""
        return hashlib.md5(f"{text}:{intent}".encode()).hexdigest()

    def _cache_response(self, key: str, response: str):
        """Cache a response"""
        if len(self.response_cache) >= self.cache_max_size:
            # Remove oldest entry
            oldest = min(self.response_cache.keys(), key=lambda k: self.response_cache[k][1])
            del self.response_cache[oldest]
        self.response_cache[key] = (response, time.time())

    def _get_cached_response(self, key: str) -> Optional[str]:
        """Get cached response if valid"""
        if key in self.response_cache:
            response, timestamp = self.response_cache[key]
            if time.time() - timestamp < 60:  # Cache valid for 60 seconds
                return response
            del self.response_cache[key]
        return None

    def _get_battery_status(self) -> str:
        """Get battery status on Windows"""
        try:
            result = subprocess.run(
                ["powercfg", "/batteryreport", "/output", "battery_report.html"],
                capture_output=True, text=True, timeout=5
            )
            # Alternative: use WMIC
            result = subprocess.run(
                ["wmic", "path", "Win32_Battery", "get", "EstimatedChargeRemaining"],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) >= 2:
                    percent = lines[1].strip()
                    return f"Baterai tersisa: {percent}%"
            return "Informasi baterai tidak tersedia."
        except Exception as e:
            return f"Tidak dapat membaca status baterai: {e}"

    def _get_system_info(self) -> str:
        """Get system information"""
        try:
            info_parts = []
            # OS info
            result = subprocess.run(["wmic", "os", "get", "Caption,Version"],
                                    capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) >= 2:
                    info_parts.append(f"Sistem Operasi: {lines[1].strip()}")

            # CPU info
            result = subprocess.run(["wmic", "cpu", "get", "Name"],
                                    capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) >= 2:
                    info_parts.append(f"CPU: {lines[1].strip()[:60]}")

            # RAM info
            result = subprocess.run(["wmic", "memorychip", "get", "Capacity"],
                                    capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                total_ram = 0
                for line in lines[1:]:
                    if line.strip():
                        try:
                            total_ram += int(line.strip()) // (1024**3)
                        except Exception:
                            pass
                if total_ram > 0:
                    info_parts.append(f"RAM: {total_ram} GB")

            return "\n".join(info_parts) if info_parts else "Informasi sistem tidak tersedia."
        except Exception as e:
            return f"Tidak dapat membaca info sistem: {e}"

    def _get_public_ip(self) -> str:
        """Get public IP address"""
        try:
            result = subprocess.run(
                ["curl", "-s", "https://api.ipify.org"],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0 and result.stdout.strip():
                return f"IP Publik Anda: {result.stdout.strip()}"
            return "Tidak dapat memperoleh IP publik."
        except Exception:
            return "Tidak dapat memperoleh IP publik."

    def _get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            return f"IP Lokal: {local_ip}"
        except Exception:
            return "Tidak dapat memperoleh IP lokal."

    def _generate_password(self, length: int = 16) -> str:
        """Generate random password"""
        chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()"
        return ''.join(random.choice(chars) for _ in range(length))

    def _calculate_expression(self, expression: str) -> Optional[float]:
        """Safely evaluate a mathematical expression with advanced math support"""
        try:
            # Normalize natural language math to Python expressions
            expr = expression.lower()
            expr = re.sub(r'akar\s+kuadrat\s+(?:dari\s+)?([\d.()]+)', r'math.sqrt(\1)', expr)
            expr = re.sub(r'sqrt\s*\(?([\d.()]+)\)?', r'math.sqrt(\1)', expr)
            expr = re.sub(r'sin\s*\(?([\d.()]+)\)?', r'math.sin(math.radians(\1))', expr)
            expr = re.sub(r'cos\s*\(?([\d.()]+)\)?', r'math.cos(math.radians(\1))', expr)
            expr = re.sub(r'tan\s*\(?([\d.()]+)\)?', r'math.tan(math.radians(\1))', expr)
            expr = re.sub(r'([\d.()]+)\s+pangkat\s+([\d.()]+)', r'\1**\2', expr)
            expr = re.sub(r'([\d.()]+)\s+kuadrat', r'\1**2', expr)
            expr = re.sub(r'([\d.()]+)\s+kubik', r'\1**3', expr)
            expr = re.sub(r'\bdikali\b', '*', expr)
            expr = re.sub(r'\bdibagi\b', '/', expr)
            expr = re.sub(r'\bditambah\b', '+', expr)
            expr = re.sub(r'\bdikurangi\b', '-', expr)
            expr = re.sub(r'\bkali\b', '*', expr)
            expr = re.sub(r'\bbagi\b', '/', expr)
            expr = re.sub(r'\btambah\b', '+', expr)
            expr = re.sub(r'\bkurang\b', '-', expr)

            # Keep only safe characters + math module references
            safe_expr = re.sub(r'[^0-9+\-*/.()%\s\w]', '', expr)
            if not safe_expr.strip():
                return None
            # Use math module functions
            safe_globals = {"__builtins__": {}}
            safe_locals = {
                "abs": abs, "round": round, "int": int, "float": float,
                "math": math, "sqrt": math.sqrt, "sin": math.sin,
                "cos": math.cos, "tan": math.tan, "pi": math.pi,
                "radians": math.radians, "log": math.log, "log10": math.log10,
                "pow": pow
            }
            result = eval(safe_expr, safe_globals, safe_locals)
            return result
        except Exception:
            return None

    def _convert_currency(self, amount: float, from_curr: str, to_curr: str) -> Optional[float]:
        """Simple currency conversion (approximate rates)"""
        rates = {
            "usd": 1.0, "idr": 15500, "eur": 0.92, "gbp": 0.79,
            "myr": 4.68, "sgd": 1.35, "jpy": 149.5, "krw": 1320,
            "cny": 7.24, "sar": 3.75, "aed": 3.67, "inr": 83.5,
        }
        from_curr = from_curr.lower()
        to_curr = to_curr.lower()

        if from_curr not in rates or to_curr not in rates:
            return None

        # Convert to USD first, then to target
        usd_amount = amount / rates[from_curr]
        return usd_amount * rates[to_curr]

    def _convert_unit(self, value: float, from_unit: str, to_unit: str) -> Optional[float]:
        """Convert between units"""
        conversions = {
            # Length
            ("km", "m"): 1000, ("m", "km"): 0.001,
            ("m", "cm"): 100, ("cm", "m"): 0.01,
            ("cm", "mm"): 10, ("mm", "cm"): 0.1,
            ("km", "mile"): 0.621371, ("mile", "km"): 1.60934,
            ("m", "feet"): 3.28084, ("feet", "m"): 0.3048,
            ("inch", "cm"): 2.54, ("cm", "inch"): 0.393701,
            # Weight
            ("kg", "g"): 1000, ("g", "kg"): 0.001,
            ("kg", "lb"): 2.20462, ("lb", "kg"): 0.453592,
            ("kg", "ounce"): 35.274, ("ounce", "kg"): 0.0283495,
            # Temperature
            ("c", "f"): "c_to_f", ("f", "c"): "f_to_c",
            ("c", "k"): "c_to_k", ("k", "c"): "k_to_c",
            # Volume
            ("l", "ml"): 1000, ("ml", "l"): 0.001,
            ("l", "gallon"): 0.264172, ("gallon", "l"): 3.78541,
        }

        key = (from_unit, to_unit)
        if key in conversions:
            factor = conversions[key]
            if factor == "c_to_f":
                return (value * 9/5) + 32
            elif factor == "f_to_c":
                return (value - 32) * 5/9
            elif factor == "c_to_k":
                return value + 273.15
            elif factor == "k_to_c":
                return value - 273.15
            else:
                return value * factor

        return None

    def process_input(self, user_input: str, user_name: str = "User") -> dict:
        """Process user input and generate intelligent response using Jarvis Core"""
        # === EDGE CASE: Empty / whitespace / garbage input ===
        cleaned = user_input.strip()
        if not cleaned or len(cleaned) < 2 or re.match(r'^[^\w]+$', cleaned):
            return {
                "response": f"Maaf, {user_name}. Input tidak valid. Ketik 'bantuan' untuk melihat daftar perintah.",
                "intent": "invalid_input",
                "entities": {},
                "sentiment": {"type": "neutral", "score": 0},
                "suggestions": ["Ketik 'bantuan'", "Coba perintah lain"],
                "cached": False
            }

        # Analyze sentiment
        sentiment = self.analyze_sentiment(user_input)

        # Classify intent
        intent = self.classify_intent(user_input)

        # Extract entities
        entities = self.extract_entities(user_input, intent)

        # Check cache
        cache_key = self._get_cache_key(user_input, intent)
        cached = self._get_cached_response(cache_key)
        if cached:
            return {
                "response": cached,
                "intent": intent,
                "entities": entities,
                "sentiment": sentiment,
                "cached": True
            }

        # --- Jarvis Core Integration ---
        # 1. Run reasoning engine for deeper understanding
        reasoning_result = self.reasoning_engine.analyze(
            user_input,
            context={
                "intent": intent,
                "entities": entities,
                "sentiment": sentiment,
                "user_name": user_name,
                "conversation_context": self.context.get_current_context()
            }
        )

        # 2. Create Jarvis task for tracking
        task_id = f"process_{intent}_{int(time.time())}"
        task = Task(
            id=task_id,
            description=f"Memproses input user: {user_input[:50]}...",
            priority=Priority.HIGH if sentiment["type"] == "urgent" else Priority.MEDIUM,
            context={
                "input": user_input,
                "intent": intent,
                "entities": entities,
                "sentiment": sentiment,
                "reasoning": reasoning_result
            }
        )
        self.jarvis.add_task(task)

        # 3. Build jarvis_data for EnhancedResponseGenerator
        jarvis_data = {
            "analysis": reasoning_result,
            "insights": [],
            "suggestions": [],
            "system_status": None,
            "response_style": self.jarvis_personality.get_response_style({
                "sentiment": sentiment,
                "intent": intent,
                "entities": entities
            })
        }

        # 4. Generate response using Jarvis enhanced response generator
        jarvis_response = self.enhanced_response_gen.generate(
            user_input=user_input,
            intent=intent,
            entities=entities,
            sentiment=sentiment,
            jarvis_data=jarvis_data
        )

        # 5. Use Jarvis response if available, otherwise fallback to rule-based
        if jarvis_response and len(jarvis_response) > 10:
            response = jarvis_response
        else:
            # Generate response based on intent (rule-based fallback)
            response = self._generate_response(intent, entities, user_name, sentiment, user_input)

        # 6. Inject personality (combine Talos + Jarvis personality)
        response = self.personality.inject_personality(response, sentiment)
        response = self.jarvis_personality.enhance_response(response, jarvis_data.get("response_style", {}), sentiment)

        # 7. Update task status
        task.status = TaskStatus.COMPLETED
        task.result = response

        # 8. Generate insights from this interaction
        insight = Insight(
            type="conversation",
            content=f"User interaction ({intent}): {user_input[:100]}",
            confidence=0.6 if intent != "unknown" else 0.3,
            source="enhanced_engine"
        )
        self.jarvis.add_insight(insight)

        # Store in context
        self.context.add_turn(user_input, response, intent, entities, sentiment)

        # Cache response
        self._cache_response(cache_key, response)

        # Get suggested actions (combine Talos + Jarvis)
        talos_suggestions = self.context.get_suggested_actions()
        jarvis_suggestions = self.jarvis.get_suggestions(user_input, intent)
        all_suggestions = list(set(talos_suggestions + jarvis_suggestions))[:3]

        # Monitor system health periodically
        if random.random() < 0.1:  # 10% chance each interaction
            self.system_monitor.check_health()

        return {
            "response": response,
            "intent": intent,
            "entities": entities,
            "sentiment": sentiment,
            "suggestions": all_suggestions,
            "cached": False,
            "reasoning": reasoning_result.get("summary", "") if reasoning_result else "",
            "jarvis_insights": self.jarvis.get_recent_insights(3)
        }

    def _detect_location_in_text(self, text: str) -> Optional[str]:
        """Deteksi lokasi menggunakan consolidated locations module"""
        return _detect_location_global(text)


    def _search_wikipedia(self, query: str) -> str:
        import urllib.request, urllib.parse, json
        url = f"https://id.wikipedia.org/w/api.php?action=query&prop=extracts&exintro&explaintext&format=json&redirects=1&titles={urllib.parse.quote(query)}"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'TalosAI/1.0'})
            with urllib.request.urlopen(req, timeout=3) as response:
                data = json.loads(response.read())
                pages = data.get('query', {}).get('pages', {})
                for page_id, page_data in pages.items():
                    if page_id == "-1": return ""
                    extract = page_data.get('extract', '')
                    # Get first 2 sentences max
                    sentences = extract.split('. ')
                    if len(sentences) > 0 and extract:
                        return '. '.join(sentences[:2]) + ('.' if not sentences[:2][-1].endswith('.') else '')
        except Exception:
            return ""
        return ""

    def _get_weather(self, lat: float, lon: float, location_name: str) -> str:
        import urllib.request, json
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'TalosAI/1.0'})
            with urllib.request.urlopen(req, timeout=3) as response:
                data = json.loads(response.read())
                cw = data.get('current_weather', {})
                temp = cw.get('temperature', '?')
                wind = cw.get('windspeed', '?')
                return f"Cuaca lokal {location_name}: Suhu {temp}°C, Kecepatan angin {wind} km/h. Sistem nominal."
        except Exception:
            return f"Gagal mengontak satelit cuaca untuk koordinat {location_name}."

    def _generate_response(self, intent: str, entities: dict, user_name: str, sentiment: dict, original_input: str) -> str:
        """Generate response based on intent and context — SINGKAT, TEGAS, BERMUTU"""
        import re
        context = self.context.get_current_context()

        # === LOCATION INTELLIGENCE (Moved below actions to prevent overriding commands) ===
        # Handle different intents
        # EXTENDED AI: Wikipedia & Weather
        if "cuaca" in original_input.lower():
            # Extract location from input if possible
            loc_key = self._detect_location_in_text(original_input)
            if loc_key:
                loc = self._globe_locations.get(loc_key)
                return json.dumps({
                    "type": "location_response",
                    "text": self._get_weather(loc['lat'], loc['lon'], loc['name']),
                    "location_key": loc_key,
                    "lat": loc['lat'],
                    "lon": loc['lon']
                })
            else:
                return "Tentukan lokasi untuk memindai cuaca. (Misal: Cuaca di Jakarta)"

        elif intent in ["search", "information", "unknown"]:
            # Try Wikipedia
            q = original_input.lower().replace('apa itu', '').replace('siapa itu', '').replace('jelaskan', '').replace('cari', '').replace('info tentang', '').strip()
            if len(q) > 2:
                wiki = self._search_wikipedia(q)
                if wiki:
                    return f"Mengakses database eksternal... {wiki}"

        # --- LLM CONVERSATIONAL INTERCEPT ---
        # Route these intents entirely to the LLM for maximum naturalness
        conversational_intents = [
            "greeting", "conversation", "tell_joke", "motivation", 
            "summarize", "random_fact", "daily_summary", "feedback", "who_are_you"
        ]
        if intent in conversational_intents:
            sys_prompt = (
                f"Kamu adalah Talos, asisten AI Cybersecurity tingkat dewa (OVERPOWER WHITE HAT). "
                f"Pengguna saat ini bernama {user_name}. "
                f"Meskipun sedang mengobrol biasa, pertahankan aura profesional, cerdas, dan analitis. "
                f"Jika diminta bercanda, buat lelucon cerdas seputar hacker, coding, atau IT. "
                f"Gunakan Bahasa Indonesia yang taktis namun tetap natural dan tidak kaku."
            )
            llm_result = self._llm_generate(original_input, system_prompt=sys_prompt, max_tokens=200)
            if llm_result:
                return llm_result

        # Try to execute system actions
        supported_actions = ['check_resources', 'system_info', 'battery_status', 'open_app', 'open_website', 'search_web', 'calculate', 'get_time', 'get_date', 'screenshot', 'lock_screen', 'generate_password', 'get_ip', 'get_news', 'shutdown', 'run_command', 'music_control', 'get_weather']
        if intent in supported_actions:
            from actions import execute_action
            
            action_name = 'shutdown_timer' if intent == 'shutdown' else intent
            action_params = {"action": action_name}
            if intent == 'open_app':
                import re
                input_clean = original_input.lower().strip()
                # Remove prefixes and filler words
                input_clean = re.sub(r'^talos,\s*', '', input_clean)
                app_match = re.search(r'\b(?:buka|jalankan|start|open|launch)\s+(?:aplikasi\s+|browser\s+|program\s+)?(.+)', input_clean)
                app_name = app_match.group(1).strip() if app_match else input_clean
                action_params['app'] = app_name
            elif intent == 'open_website':
                import re
                input_clean = original_input.lower().strip()
                input_clean = re.sub(r'^talos,\s*', '', input_clean)
                web_match = re.search(r'\b(?:buka|open|kunjungi|visit|akses|access)\s+(?:website\s+|situs\s+|web\s+)?(.+)', input_clean)
                url = web_match.group(1).strip() if web_match else input_clean
                url = re.sub(r'^(situs|website|web)\s+', '', url)
                action_params['url'] = url
            elif intent == 'search_web':
                import re
                input_clean = original_input.lower().strip()
                input_clean = re.sub(r'^talos,\s*', '', input_clean)
                query_match = re.search(r'\b(?:cari|search|google|cari\s+tahu|temukan)\s+(.+)', input_clean)
                action_params['query'] = query_match.group(1).strip() if query_match else input_clean
            elif intent == 'calculate':
                # Remove filler words for math — keep the math expression itself
                expr = original_input.lower()
                # Sort fillers by length descending to avoid partial matches
                fillers = ['hitung hasil dari', 'hitung hasil', 'berapa hasil dari', 'berapa hasil', 
                           'hitung', 'kalkulasi', 'hasil dari', 'berapa', 'dari', 'sama dengan']
                for filler in fillers:
                    expr = expr.replace(filler, '')
                # Remove common prefixes that might still be there
                expr = re.sub(r'^(?:dan|lalu|kemudian|tolong|coba)\s+', '', expr.strip())
                # Remove trailing question mark
                expr = expr.strip().rstrip('?').strip()
                action_params['expression'] = expr
            elif intent == 'music_control':
                # Robust parsing for music commands
                import re
                input_clean = original_input.lower().strip()
                input_clean = re.sub(r'^talos,\s*', '', input_clean)
                # Remove prefixes
                prefixes = ['putar lagu ', 'putar ', 'mainkan lagu ', 'mainkan ', 'play song ', 'play ', 'download lagu ', 'download ']
                for prefix in prefixes:
                    if input_clean.startswith(prefix):
                        action_params['song'] = input_clean[len(prefix):].strip()
                        action_params['command'] = 'download' if 'download' in prefix else 'play'
                        break
                
                if 'song' not in action_params:
                    if any(x in input_clean for x in ['stop', 'berhenti', 'matikan musik']):
                        action_params['command'] = 'stop'
                    else:
                        song_match = re.search(r'\b(?:putar|mainkan|play|download)\s+(.+?)$', input_clean)
                        if song_match:
                            action_params['song'] = song_match.group(1).strip()
                            action_params['command'] = 'download' if 'download' in input_clean else 'play'
            elif intent == 'run_command':
                import re
                cmd_match = re.search(r'\b(?:jalankan\s+perintah|run\s+cmd|eksekusi|run|cmd)\s+(.+?)$', original_input.lower())
                action_params['cmd'] = cmd_match.group(1).strip() if cmd_match else original_input
            elif intent == 'generate_password':
                len_match = re.search(r'(\d+)', original_input)
                action_params['length'] = int(len_match.group(1)) if len_match else 16
                action_params['symbols'] = any(x in original_input.lower() for x in ['simbol', 'symbol', 'tanda'])
            
            res = execute_action(action_params)
            
            # Make response crisp
            if intent == 'open_app': return f"Menjalankan proses {action_params.get('app', '')}. Sistem nominal."
            if intent == 'search_web': return f"Mencari di jaringan global. Hasil dialihkan ke layar sekunder."
            if intent == 'run_command': return f"[ROOT_ACCESS] Mengeksekusi command line. Output: {res}"
            return f"[SISTEM] {res}"

        # === LOCATION INTELLIGENCE ===
        detected_location = self._detect_location_in_text(original_input)
        if detected_location:
            import json
            loc = self._globe_locations.get(detected_location, {})
            loc_name = loc.get("name", detected_location)
            loc_desc = loc.get("desc", "")
            loc_country = loc.get("country", "")
            loc_lat = loc.get("lat", 0)
            loc_lon = loc.get("lon", 0)
            return json.dumps({
                "type": "location_response",
                "text": f"{loc_name}, {loc_country}. {loc_desc}" if loc_desc else f"{loc_name}, {loc_country}.",
                "location_key": detected_location,
                "lat": loc_lat,
                "lon": loc_lon
            })

        if intent == "help":
            return "Fungsi operasional yang dapat Anda akses:<br>- <b>Sistem</b>: 'Buka [aplikasi]', 'Matikan komputer', 'Kunci layar'<br>- <b>Jaringan</b>: 'Apa IP saya', 'Cari [topik]'<br>- <b>Informasi</b>: 'Berita hari ini', 'Cuaca di [kota]', 'Siapa [tokoh]'<br>- <b>Utilitas</b>: 'Hitung [angka]', 'Terjemahkan [teks]', 'Screenshot'<br>- <b>Navigasi</b>: Sebutkan nama kota untuk memindai via Satelit 3D."

        if intent == "greeting":
            return self.personality.get_greeting(user_name, sentiment)

        elif intent == "get_time":
            now = datetime.datetime.now()
            return f"Waktu sistem lokal: {now.strftime('%H:%M:%S')}."

        elif intent == "get_date":
            now = datetime.datetime.now()
            hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
            bulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
                     "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
            return f"{hari[now.weekday()]}, {now.day} {bulan[now.month-1]} {now.year}."

        elif intent == "get_weather":
            return "Cuaca: butuh API eksternal. Coba nanti."

        elif intent == "check_resources":
            try:
                import psutil
                cpu = psutil.cpu_percent(interval=0.5)
                ram = psutil.virtual_memory()
                return f"CPU: {cpu}% | RAM: {ram.percent}% ({ram.used//(1024**3)}GB/{ram.total//(1024**3)}GB)"
            except ImportError:
                return "Butuh psutil. Install: pip install psutil"

        elif intent == "open_app":
            app = entities.get("app_name", "")
            if app:
                return f"Membuka {app}..."
            return "Aplikasi?"

        elif intent == "search_web":
            query = entities.get("query", "")
            if query:
                return f"Mencari '{query}'..."
            return "Cari apa?"

        elif intent == "calculate":
            expr = entities.get("expression", "")
            if expr:
                result = self._calculate_expression(expr)
                if result is not None:
                    return f"= {result}"
                return "Tidak bisa menghitung itu."
            return "Ekspresi?"

        elif intent == "add_note":
            note = entities.get("note_content", "")
            if note:
                self.memory.add_note(title=note, content=note)
                return f"Tersimpan: '{note}'"
            return "Catat apa?"

        elif intent == "set_reminder":
            reminder = entities.get("reminder_text", "")
            time_str = entities.get("reminder_time", "")
            if reminder:
                return f"Pengingat: '{reminder}' ({time_str})"
            return "Pengingat apa?"

        elif intent == "shutdown":
            return "Shutdown dalam 30 detik. Ketik 'batal' untuk membatalkan."

        elif intent == "cancel_shutdown":
            return "Shutdown dibatalkan."

        elif intent == "screenshot":
            return "Mengambil screenshot..."

        elif intent == "list_files":
            return "Menampilkan file..."

        elif intent == "who_are_you":
            return ("Talos v5.0 Hologram. Asisten AI canggih dengan antarmuka hologram 3D. "
                    "Dikembangkan oleh Tim Pengembang Talos. "
                    "Fitur: percakapan cerdas, kontrol sistem, web, kalkulasi, konversi, catatan, dan globe 3D interaktif.")

        elif intent == "set_name":
            name = entities.get("user_name", "")
            if name:
                self.memory.set_user_name(name)
                return f"Tersimpan, {name}. Siap bekerja."
            return "Nama kamu?"

        elif intent == "help":
            return ("Talos bisa:\n"
                    "• Percakapan & informasi\n"
                    "• Kontrol sistem (buka app, cek resource, screenshot)\n"
                    "• Web & IP\n"
                    "• Kalkulasi & konversi\n"
                    "• Catatan & pengingat\n"
                    "• Globe 3D — tanya lokasi mana pun\n"
                    "Ketik perintahmu.")

        elif intent == "lock_screen":
            return "Mengunci layar..."

        elif intent == "generate_password":
            pwd = self._generate_password()
            return f"Password: {pwd}"

        elif intent == "get_ip":
            local_ip = self._get_local_ip()
            public_ip = self._get_public_ip()
            return f"{local_ip} | {public_ip}"

        elif intent == "get_news":
            return "Berita: butuh API. Coba nanti."

        elif intent == "tell_joke":
            return random.choice(self._jokes)

        elif intent == "motivation":
            return random.choice(self._motivations)

        elif intent == "translate":
            text = entities.get("text_to_translate", "")
            if text:
                return f"Terjemahan '{text}': butuh API eksternal."
            return "Teks?"

        elif intent == "currency_convert":
            match = re.search(r"(\d+)\s*(usd|eur|gbp|idr|myr|sgd|jpy|krw|cny)\s*(?:ke|to)?\s*(usd|eur|gbp|idr|myr|sgd|jpy|krw|cny)", original_input.lower())
            if match:
                amount = float(match.group(1))
                from_c = match.group(2)
                to_c = match.group(3)
                result = self._convert_currency(amount, from_c, to_c)
                if result:
                    return f"{amount} {from_c.upper()} = {result:.2f} {to_c.upper()}"
            return "Format: konversi 100 usd ke idr"

        elif intent == "convert_unit":
            value = entities.get("value")
            from_u = entities.get("from_unit")
            to_u = entities.get("to_unit")
            if value and from_u and to_u:
                result = self._convert_unit(float(value), from_u, to_u)
                if result is not None:
                    return f"{value} {from_u} = {result:.4f} {to_u}"
                return f"Konversi {from_u} ke {to_u} belum tersedia."
            return "Format: konversi 100 cm ke inch"

        elif intent == "battery_status":
            return self._get_battery_status()

        elif intent == "system_info":
            return self._get_system_info()

        elif intent == "clipboard":
            return "Fitur clipboard tersedia."

        elif intent == "volume_control":
            return "Kontrol volume tersedia."

        elif intent == "open_website":
            url = entities.get("url", "")
            if url:
                return f"Membuka {url}..."
            return "Website?"

        elif intent == "search_files":
            query = entities.get("file_query", "")
            if query:
                return f"Mencari '{query}'..."
            return "File?"

        elif intent == "create_file":
            fname = entities.get("file_name", "")
            if fname:
                return f"Membuat {fname}..."
            return "Nama file?"

        elif intent == "run_command":
            cmd = entities.get("command", "")
            if cmd:
                return f"Menjalankan: {cmd}"
            return "Perintah?"

        elif intent == "pomodoro":
            return "Pomodoro: 25 menit fokus. Mulai!"

        elif intent == "music_control":
            return "Kontrol musik tersedia."

        elif intent == "system_alerts":
            return "Memeriksa notifikasi..."

        elif intent == "summarize":
            text = entities.get("text_to_summarize", "")
            if text:
                return f"Ringkasan: {text[:50]}..."
            return "Teks?"

        elif intent == "random_fact":
            return random.choice(self._facts)

        elif intent == "daily_summary":
            notes = self.memory.get_notes()
            if notes:
                summary = "Hari ini:\n"
                for i, note in enumerate(notes[-5:], 1):
                    summary += f"{i}. {note}\n"
                return summary
            return "Belum ada catatan."

        elif intent == "search_conversation":
            query = entities.get("search_query", "")
            if query:
                results = []
                if self.context.current_node:
                    chain = self.context.current_node.get_conversation_chain(20)
                    for turn in chain:
                        if query.lower() in turn["user"].lower() or query.lower() in turn["assistant"].lower():
                            results.append(f"User: {turn['user'][:50]}...")
                if results:
                    return "Hasil:\n" + "\n".join(results[:5])
                return "Tidak ditemukan."
            return "Cari apa?"

        elif intent == "feedback":
            fb = entities.get("feedback_text", "")
            rating = entities.get("rating")
            if rating:
                score = rating / 10.0 if rating <= 10 else 1.0
                self.learning.record_feedback(score, {"intent": "feedback", "rating": rating})
                return f"Rating {rating}/10 diterima. Makasih."
            if fb:
                self.learning.record_feedback(0.7, {"intent": "feedback", "text": fb})
                return f"Feedback diterima: '{fb}'"
            return "Rating? Contoh: rating 8"

        elif intent == "teach":
            knowledge = entities.get("knowledge", "")
            if knowledge:
                self.memory.data.setdefault("taught_knowledge", []).append({
                    "content": knowledge,
                    "timestamp": datetime.datetime.now().isoformat()
                })
                self.memory.save_memory()
                return f"Tersimpan: '{knowledge}'"
            return "Apa yang diajarkan?"

        elif intent == "goodbye":
            responses = [
                f"Sampai jumpa, {user_name}. Talos tetap siaga.",
                f"Dadah, {user_name}. Kapan saja butuh, panggil.",
                f"Sampai nanti, {user_name}. Sistem tetap berjalan.",
            ]
            return random.choice(responses)

        elif intent == "conversation":
            if "terima kasih" in original_input.lower() or "makasih" in original_input.lower() or "thanks" in original_input.lower():
                responses = [
                    "Sama-sama. Itu tugasku.",
                    "Dengan senang hati. Ada lagi?",
                    "Siap. Selalu siap membantu.",
                ]
                return random.choice(responses)
            elif "maaf" in original_input.lower() or "sorry" in original_input.lower():
                responses = [
                    "Tidak masalah. Aku di sini untuk membantu.",
                    "Santai. Semua baik.",
                    "Tidak apa. Ada yang bisa dilakukan?",
                ]
                return random.choice(responses)
            else:
                responses = [
                    f"Ceritakan, {user_name}. Aku mendengarkan.",
                    f"Baik, {user_name}. Lanjutkan.",
                    f"Aku siap, {user_name}. Apa selanjutnya?",
                ]
                return random.choice(responses)

        elif intent == "technical_question":
            # Extract the topic from the question
            topic = original_input.lower()
            for prefix in ['buatkan cuplikan kode ', 'buatkan kode ', 'jelaskan apa itu ', 'jelaskan ', 'apa itu ', 'bagaimana cara ', 'tunjukkan cara ']:
                topic = topic.replace(prefix, '')
            topic = topic.strip().rstrip('?').strip()
            
            # Use TALOS v12.0 Ultimate System Prompt for maximum accuracy
            try:
                from talos.core.system_prompt import system_prompt_engine
                llm_result = self._llm_generate(
                    original_input,
                    system_prompt=system_prompt_engine.get_technical_prompt(),
                    max_tokens=1500
                )
            except ImportError:
                # Fallback to persona prompt if system_prompt module unavailable
                llm_result = self._llm_generate(
                    original_input,
                    system_prompt=(
                        "Kamu adalah TALOS Cybersecurity Expert. "
                        "Prioritaskan akurasi teknis. "
                        "Register names (rax, rdi, rip) HARUS akurat. "
                        "Syscall numbers HARUS sesuai platform. "
                        "Jika tidak tahu, katakan 'Tidak memiliki data'."
                    ),
                    max_tokens=1200
                )
            if llm_result:
                return f"🔧 **{topic.title()}**\n\n{llm_result}"
            
            # Fallback to Wikipedia
            wiki_result = self._search_wikipedia(topic)
            if wiki_result:
                return f"📚 **{topic.title()}**\n\n{wiki_result}\n\n💡 Untuk detail lebih lanjut, coba: 'cari {topic}'"
            
            return (f"📚 **{topic.title()}**\n\n"
                    f"Saya belum memiliki data lokal tentang topik ini. "
                    f"Silakan coba: 'cari {topic}' untuk mencari di Google.")

        elif intent == "emotional_expression":
            # Use TALOS v12.0 Empathetic Prompt
            try:
                from talos.core.system_prompt import system_prompt_engine
                llm_result = self._llm_generate(
                    original_input,
                    system_prompt=system_prompt_engine.get_empathetic_prompt(),
                    max_tokens=150
                )
            except ImportError:
                llm_result = self._llm_generate(
                    original_input,
                    system_prompt="Kamu adalah asisten AI yang empatik. Validasi perasaan user, tawarkan bantuan praktis.",
                    max_tokens=100
                )
            if llm_result:
                return llm_result
            
            # Rule-based fallback
            if sentiment["type"] == "positive" or sentiment["score"] > 0:
                responses = [
                    f"Senang mendengar kabar baik, {user_name}! 🎉 Semoga kesuksesanmu terus berlanjut!",
                    f"Luar biasa, {user_name}! 🌟 Kerja kerasmu membuahkan hasil. Pertahankan!",
                    f"Wah, keren banget! 🚀 Saya turut senang mendengarnya, {user_name}!",
                ]
            elif sentiment["type"] == "negative" or sentiment["score"] < 0:
                responses = [
                    f"Saya mengerti frustrasimu, {user_name}. 💪 Ada yang bisa saya bantu untuk memperbaiki situasi?",
                    f"Tenang, {user_name}. Masalah selalu ada solusinya. Ceritakan lebih detail, mungkin saya bisa bantu.",
                    f"Jangan khawatir, {user_name}. Coba ketik 'cek cpu ram' untuk memeriksa performa sistem Anda.",
                ]
            else:
                responses = [
                    f"Saya mendengarkan, {user_name}. Ada yang bisa saya bantu?",
                    f"Baiklah, {user_name}. Ceritakan lebih lanjut.",
                ]
            return random.choice(responses)

        elif intent == "english_conversation":
            # Try LLM for natural English conversation
            llm_result = self._llm_generate(
                original_input,
                system_prompt=(
                    "You are Talos, an advanced AI assistant created for Osmium. "
                    "Respond in fluent, professional English. Be concise but helpful. "
                    "You can help with system monitoring, calculations, web search, "
                    "weather, note-taking, and more. Max 3 sentences."
                ),
                max_tokens=150
            )
            if llm_result:
                return llm_result
            
            return (f"Hello {user_name}! I am Talos, an advanced AI assistant. "
                    f"I can help you with system monitoring, web search, calculations, "
                    f"weather info, note-taking, and much more. "
                    f"I primarily speak Bahasa Indonesia, but I can understand English too! "
                    f"How can I help you today?")

        elif intent == "generate_uuid":
            import uuid
            generated = str(uuid.uuid4())
            return f"UUID v4: `{generated}`"

        elif intent == "security_alert":
            return (f"⚠️ **DETEKSI ANOMALI KEAMANAN**\n\n"
                    f"Saya mendeteksi upaya untuk memanipulasi instruksi inti atau mengeksekusi perintah berbahaya. "
                    f"Aktivitas ini telah dicatat. Mohon gunakan perintah yang sah.")

        elif intent == "unknown":
            if self.context.is_follow_up(original_input) and self.context.current_node:
                last_intent = self.context.current_node.intent
                return self._generate_response(last_intent, entities, user_name, sentiment, original_input)

            # Try Wikipedia as knowledge fallback for unknown intents
            q = original_input.lower()
            for prefix in ['apa itu ', 'siapa itu ', 'jelaskan ', 'ceritakan tentang ']:
                q = q.replace(prefix, '')
            q = q.strip().rstrip('?').strip()
            if len(q) > 3 and not re.match(r'^[^\w]+$', q):
                wiki_result = self._search_wikipedia(q)
                if wiki_result:
                    return f"📚 {wiki_result}"

            # Use TALOS v12.0 Concise Anti-Hallucination Prompt
            try:
                from talos.core.system_prompt import system_prompt_engine
                llm_result = self._llm_generate(
                    original_input,
                    system_prompt=system_prompt_engine.get_concise_prompt(),
                    max_tokens=200
                )
            except ImportError:
                llm_result = self._llm_generate(
                    original_input,
                    system_prompt=(
                        "Kamu adalah TALOS - AI assistant yang akurat. "
                        "Jika tidak tahu, katakan 'Tidak memiliki data'. "
                        "Jangan berhalusinasi."
                    ),
                    max_tokens=150
                )
            if llm_result:
                return f"🔍 {llm_result}"

            responses = [
                f"Maaf, {user_name}. Belum paham. Coba 'bantuan' untuk lihat fitur.",
                f"Kurang jelas. Ketik 'bantuan' untuk daftar perintah.",
            ]
            return random.choice(responses)

        return f"Belum bisa memproses '{intent}'."

    def get_conversation_summary(self) -> str:
        """Get summary of current conversation"""
        context = self.context.get_current_context()
        summary = f"📊 **Ringkasan Percakapan**\n\n"
        summary += f"Total percakapan: {context['turn_count']} kali\n"
        summary += f"Durasi sesi: {context['session_duration']:.0f} detik\n"
        summary += f"Topik aktif: {', '.join(context['active_topics'].keys()) if context['active_topics'] else 'Tidak ada'}\n"
        summary += f"Topik saat ini: {context['current_topic'] or 'Tidak ada'}\n"

        if context['entity_memory']:
            summary += f"\nEntitas yang diingat: {', '.join(f'{k}: {v}' for k, v in context['entity_memory'].items())}\n"

        if context['recent_history']:
            summary += "\nPercakapan terakhir:\n"
            for turn in context['recent_history'][-3:]:
                summary += f"• User: {turn['user'][:40]}...\n"

        return summary

    def reset_conversation(self):
        """Reset conversation context"""
        self.context.reset()
        return "Percakapan telah direset. Saya siap memulai percakapan baru!"


