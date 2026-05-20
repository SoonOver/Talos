"""
Talos Server v5.0 - Hologram Interface
=======================================
FastAPI server dengan endpoint untuk:
- Chat dengan AI (singkat, tegas, berbobot)
- 3D Hologram Globe dengan 80+ lokasi global
- Text-to-Speech via browser Web Speech API
- Manajemen memori, catatan, pengingat
- Pencarian lokasi cerdas
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import json
import datetime
import re
import logging
import math
import secrets
import urllib.error
import urllib.parse
import urllib.request

from locations import (
    LOCATIONS, detect_location, get_location_info, get_all_locations_3d,
    search_locations, find_nearby, get_countries, build_location_response,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("talos-server")

app = FastAPI(title="Talos v5.0 Hologram", version="5.0")

# CORS — restrict in production
ALLOWED_ORIGINS = os.getenv("TALOS_CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Resolve paths relative to this file, not CWD
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_STATIC_DIR = os.path.join(_BASE_DIR, "static")
_TEMPLATES_DIR = os.path.join(_BASE_DIR, "templates")
_WORLDWIDEVIEW_DIR = os.path.join(_BASE_DIR, "worldwideview")
_WORLDWIDEVIEW_ENV_PATH = os.path.join(_WORLDWIDEVIEW_DIR, ".env.local")
_WORLDWIDEVIEW_EXAMPLE_PATH = os.path.join(_WORLDWIDEVIEW_DIR, ".env.example")
_TALOS_SETUP_PATH = os.path.join(_BASE_DIR, "talos_setup.json")
_DEFAULT_WORLDWIDEVIEW_URL = "http://127.0.0.1:3000/talos"

app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")
templates = Jinja2Templates(directory=_TEMPLATES_DIR)
templates.env.globals.update(zip=zip)
templates.env.cache = None


def _load_setup_config() -> dict:
    try:
        with open(_TALOS_SETUP_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_setup_config(data: dict) -> None:
    safe = {
        "worldwideview_url": _normalize_worldwideview_url(data.get("worldwideview_url")),
        "updated_at": datetime.datetime.now().isoformat(),
    }
    with open(_TALOS_SETUP_PATH, "w", encoding="utf-8") as f:
        json.dump(safe, f, indent=2)


def _get_worldwideview_url() -> str:
    return (
        os.getenv("WORLDWIDEVIEW_URL")
        or _load_setup_config().get("worldwideview_url")
        or _DEFAULT_WORLDWIDEVIEW_URL
    )


def _normalize_worldwideview_url(value: str | None) -> str:
    url = str(value or "").strip()[:500] or _DEFAULT_WORLDWIDEVIEW_URL
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return _DEFAULT_WORLDWIDEVIEW_URL
    return url.rstrip("/")


def _read_env_values(path: str) -> dict:
    values = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
    except OSError:
        pass
    return values


def _is_url_online(url: str, timeout: float = 1.5) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "TalosSetup/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status < 500
    except urllib.error.HTTPError as exc:
        return exc.code < 500
    except (urllib.error.URLError, TimeoutError, ValueError):
        return False


def _write_worldwideview_env(data: dict) -> None:
    existing = _read_env_values(_WORLDWIDEVIEW_ENV_PATH)
    auth_secret = str(data.get("auth_secret") or existing.get("AUTH_SECRET") or secrets.token_hex(32))[:256]
    database_url = str(
        data.get("database_url")
        or existing.get("DATABASE_URL")
        or "postgresql://postgres:postgres@localhost:5432/worldwideview"
    )[:500]
    edition = str(data.get("edition") or existing.get("NEXT_PUBLIC_WWV_EDITION") or "local")[:32]
    teardown = str(data.get("teardown_db_on_exit") or existing.get("WWV_TEARDOWN_DB_ON_EXIT") or "false").lower()
    if teardown not in {"true", "false"}:
        teardown = "false"

    env_values = {
        "DATABASE_URL": database_url,
        "AUTH_SECRET": auth_secret,
        "NEXT_PUBLIC_CESIUM_ION_TOKEN": str(data.get("cesium_token") or existing.get("NEXT_PUBLIC_CESIUM_ION_TOKEN") or "")[:1000],
        "NEXT_PUBLIC_BING_MAPS_KEY": str(data.get("bing_maps_key") or existing.get("NEXT_PUBLIC_BING_MAPS_KEY") or "")[:1000],
        "NEXT_PUBLIC_GOOGLE_MAPS_API_KEY": str(data.get("google_maps_key") or existing.get("NEXT_PUBLIC_GOOGLE_MAPS_API_KEY") or "")[:1000],
        "NEXT_PUBLIC_SUPABASE_URL": existing.get("NEXT_PUBLIC_SUPABASE_URL", ""),
        "NEXT_PUBLIC_SUPABASE_ANON_KEY": existing.get("NEXT_PUBLIC_SUPABASE_ANON_KEY", ""),
        "SUPABASE_SERVICE_ROLE_KEY": existing.get("SUPABASE_SERVICE_ROLE_KEY", ""),
        "SUPABASE_DATABASE_URL": existing.get("SUPABASE_DATABASE_URL", ""),
        "OPENSKY_CREDENTIALS": existing.get("OPENSKY_CREDENTIALS", ""),
        "ACLED_EMAIL": existing.get("ACLED_EMAIL", ""),
        "ACLED_PASSWORD": existing.get("ACLED_PASSWORD", ""),
        "WWV_BRIDGE_TOKEN": existing.get("WWV_BRIDGE_TOKEN", ""),
        "NEXT_PUBLIC_DEMO_DEFAULT_PLUGINS": existing.get("NEXT_PUBLIC_DEMO_DEFAULT_PLUGINS", ""),
        "NEXT_PUBLIC_WWV_EDITION": edition,
        "WWV_TEARDOWN_DB_ON_EXIT": teardown,
    }

    os.makedirs(_WORLDWIDEVIEW_DIR, exist_ok=True)
    lines = [
        "# WorldWideView local environment generated by Talos.",
        "# This file is intentionally gitignored. Do not commit it.",
        "",
    ]
    lines.extend(f"{key}={value}" for key, value in env_values.items())
    with open(_WORLDWIDEVIEW_ENV_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def _worldwideview_setup_status() -> dict:
    url = _normalize_worldwideview_url(_get_worldwideview_url())
    bundled = os.path.exists(os.path.join(_WORLDWIDEVIEW_DIR, "package.json"))
    env_exists = os.path.exists(_WORLDWIDEVIEW_ENV_PATH)
    url_online = _is_url_online(url) if bundled else False
    return {
        "bundled": bundled,
        "env_exists": env_exists,
        "env_example_exists": os.path.exists(_WORLDWIDEVIEW_EXAMPLE_PATH),
        "url": url,
        "url_online": url_online,
        "should_setup": bundled and (not env_exists or not url_online),
        "env_file": "worldwideview/.env.local",
        "dev_command": "cd worldwideview && pnpm install && pnpm dev",
    }

# Global engine (lazy-loaded)
_engine = None

DEFAULT_CHAT_RESULT = {
    "response": "",
    "intent": "CHAT",
    "sentiment": {"type": "neutral", "score": 0},
    "suggestions": [],
}

MAP_INTENTS = {"map", "location", "geocode", "weather"}
MAP_KEYWORDS = (
    "peta", "map", "maps", "lokasi", "posisi", "koordinat", "kota",
    "kabupaten", "provinsi", "tampilkan", "lihat",
    "zoom", "arah", "di mana", "dimana",
)


def get_engine():
    global _engine
    if _engine is None:
        from enhanced_engine import EnhancedTalosEngine
        _engine = EnhancedTalosEngine()
    return _engine


def _extract_json_object(text: str) -> dict:
    """Extract a JSON object from an LLM response without trusting markdown fences."""
    if not text:
        return {}

    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return {}

    try:
        parsed = json.loads(cleaned[start:end + 1])
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _understand_with_llm(engine, user_input: str) -> dict:
    """Use the local LLM as the primary intent and entity router."""
    if not engine or not getattr(engine, "_llm_generate", None):
        return {}

    system_prompt = (
        "Kamu adalah intent router TALOS untuk input teks atau transkrip mic Bahasa Indonesia. "
        "Balas JSON valid saja, tanpa markdown dan tanpa penjelasan. "
        "Schema wajib: {\"intent\":\"map|weather|question|command|chat\","
        "\"location_query\":string|null,\"needs_map\":boolean,\"response\":string|null}. "
        "Pakai intent map bila user meminta cari/tampilkan/lihat/zoom peta, kota, kabupaten, "
        "lokasi, koordinat, atau tempat tertentu. location_query harus berisi nama lokasi mentah, "
        "contoh: \"Wonogiri\". Jangan membuat koordinat. "
        "Untuk command sistem seperti buka aplikasi, jalankan perintah, screenshot, atau hitung, "
        "pakai intent command dan response null. "
        "Untuk obrolan/pertanyaan biasa, isi response singkat dan natural sebagai TALOS."
    )

    raw = engine._llm_generate(user_input, system_prompt=system_prompt, max_tokens=180)
    parsed = _extract_json_object(raw or "")
    if not parsed:
        return {}

    intent = str(parsed.get("intent") or "").strip().lower()
    location_query = parsed.get("location_query")
    response = parsed.get("response")

    return {
        "intent": intent,
        "location_query": str(location_query).strip() if location_query else None,
        "needs_map": bool(parsed.get("needs_map")) or intent in MAP_INTENTS,
        "response": str(response).strip() if response else None,
    }


def _resolve_location_key(user_input: str, location_query: str | None = None) -> str | None:
    """Resolve LLM-extracted location names against Talos' optional local fallback DB."""
    for candidate in (location_query, user_input):
        if not candidate:
            continue
        key = detect_location(candidate)
        if key:
            return key

    if not location_query:
        return None

    cleaned = re.sub(
        r"\b(cari|carikan|tampilkan|lihat|peta|map|maps|kota|kabupaten|provinsi|lokasi|di|ke|menuju)\b",
        " ",
        location_query.lower(),
    )
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if not cleaned:
        return None

    results = search_locations(cleaned)
    return results[0]["key"] if results else None


def _fallback_location_query(user_input: str) -> str | None:
    """Last-resort cleanup when the LLM is unavailable or returns no entity."""
    cleaned = re.sub(
        r"\b(talos|tolong|coba|cari|carikan|tampilkan|lihat|peta|map|maps|kota|kabupaten|provinsi|lokasi|posisi|koordinat|di|ke|menuju|dimana|mana)\b",
        " ",
        user_input.lower(),
    )
    cleaned = re.sub(r"[^a-z0-9_\-\s]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or None


def _is_map_request(user_input: str, understanding: dict, location_key: str | None) -> bool:
    lower = user_input.lower()
    if understanding.get("needs_map"):
        return True
    if str(understanding.get("intent") or "").lower() in MAP_INTENTS:
        return True
    if understanding.get("location_query") and any(keyword in lower for keyword in MAP_KEYWORDS):
        return True
    if any(keyword in lower for keyword in MAP_KEYWORDS) and _fallback_location_query(user_input):
        return True
    return bool(location_key and any(keyword in lower for keyword in MAP_KEYWORDS))


def _build_llm_location_response(engine, user_input: str, location_data: dict) -> str:
    """Let the LLM word the response, while coordinates/facts come from local data."""
    fallback = build_location_response(location_data, user_input)
    if not engine or not getattr(engine, "_llm_generate", None):
        return fallback

    fact_block = (
        f"Nama: {location_data['name']}\n"
        f"Deskripsi: {location_data['desc']}\n"
        f"Negara: {location_data.get('country', '')}\n"
        f"Landmark: {location_data.get('landmark', '')}\n"
        f"Koordinat: {location_data['lat']}, {location_data['lon']}"
    )
    system_prompt = (
        "Kamu TALOS. Jawab singkat, natural, dan operasional. "
        "Gunakan hanya fakta lokasi yang diberikan. Jangan menambah koordinat atau fakta baru. "
        "Sebutkan bahwa peta sedang diarahkan ke lokasi tersebut."
    )
    prompt = f"User: {user_input}\n\nFakta lokasi:\n{fact_block}"
    text = engine._llm_generate(prompt, system_prompt=system_prompt, max_tokens=140)
    return text.strip() if text and len(text.strip()) > 8 else fallback


def _safe_engine_process(engine, user_input: str, user_name: str) -> dict:
    """Run the heavy engine without letting model/action failures become HTTP 500."""
    if not engine:
        return DEFAULT_CHAT_RESULT.copy()
    try:
        result = engine.process_input(user_input, user_name)
        return result if isinstance(result, dict) else DEFAULT_CHAT_RESULT.copy()
    except Exception as exc:
        logger.exception("Engine process error: %s", exc)
        return DEFAULT_CHAT_RESULT.copy()


def _sentiment_type(result: dict) -> str:
    sentiment = result.get("sentiment") if isinstance(result, dict) else None
    return sentiment.get("type", "neutral") if isinstance(sentiment, dict) else "neutral"


# ============================================================
# MAIN ENDPOINTS
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Render Talos with the WorldWideView geospatial viewport embedded."""
    locations_for_client = {
        key: get_location_info(key)
        for key in LOCATIONS
    }
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "worldwideview_url": _get_worldwideview_url(),
            "locations_json": json.dumps(locations_for_client),
        },
    )


@app.get("/api/worldwideview/setup-status")
async def worldwideview_setup_status():
    """Return local WorldWideView setup state without exposing secrets."""
    return _worldwideview_setup_status()


@app.post("/api/worldwideview/setup")
async def worldwideview_setup(request: Request):
    """Create or update the local WorldWideView .env.local file."""
    if not os.path.exists(os.path.join(_WORLDWIDEVIEW_DIR, "package.json")):
        return JSONResponse({"error": "WorldWideView bundle tidak ditemukan."}, status_code=404)

    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)

    try:
        _write_worldwideview_env(data)
        _save_setup_config({"worldwideview_url": data.get("worldwideview_url")})
    except OSError as exc:
        logger.exception("WorldWideView setup write error: %s", exc)
        return JSONResponse({"error": "Gagal menulis konfigurasi WorldWideView."}, status_code=500)

    status = _worldwideview_setup_status()
    return {
        "message": "WorldWideView env lokal siap.",
        "status": status,
    }


@app.post("/chat")
@app.post("/api/chat")
async def chat(request: Request):
    """Main chat endpoint — Talos menjawab dengan singkat, tegas, berbobot"""
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)

    user_input = str(data.get("message", "")).strip()
    if not user_input:
        return JSONResponse({
            "response": "Silakan ketik pesan. Talos siap mendengar.",
            "reply": "Silakan ketik pesan. Talos siap mendengar.",
            "intent": "CHAT",
            "sentiment": "neutral",
            "suggestions": [],
            "action": None,
            "location": None,
            "tts": "Silakan ketik pesan. Talos siap mendengar."
        })

    # Limit input length to prevent abuse
    if len(user_input) > 2000:
        user_input = user_input[:2000]

    engine = None
    user_name = "User"
    try:
        engine = get_engine()
        user_name = engine.memory.get_user_name()
    except Exception as exc:
        logger.exception("Engine init error: %s", exc)

    # LLM-first understanding: intent and location extraction come from the model.
    understanding = _understand_with_llm(engine, user_input)
    location_query = understanding.get("location_query")

    # Resolve only as a local fallback; WorldWideView is the source of truth for free-form map search.
    location_key = _resolve_location_key(user_input, location_query)
    location_data = get_location_info(location_key) if location_key else None
    map_request = _is_map_request(user_input, understanding, location_key)
    if map_request and not location_query:
        if location_data:
            location_query = location_data["name"]
        else:
            location_query = _fallback_location_query(user_input)

    if map_request:
        result = {
            "response": "",
            "intent": understanding.get("intent") or "location",
            "sentiment": {"type": "neutral", "score": 0},
            "suggestions": [],
        }
    elif understanding.get("response") and understanding.get("intent") not in {"command", *MAP_INTENTS}:
        result = {
            "response": understanding["response"],
            "intent": understanding.get("intent", "CHAT"),
            "sentiment": {"type": "neutral", "score": 0},
            "suggestions": [],
        }
    else:
        # Process input through engine as fallback/action executor.
        result = _safe_engine_process(engine, user_input, user_name)

    # Build response
    response_text = str(result.get("response") or "")

    # Check if engine returned a location JSON response
    engine_location = None
    try:
        parsed = json.loads(response_text)
        if isinstance(parsed, dict) and parsed.get("type") == "location_response":
            engine_location = {
                "key": parsed.get("location_key"),
                "lat": parsed.get("lat"),
                "lon": parsed.get("lon"),
                "text": parsed.get("text", "")
            }
            response_text = parsed.get("text", response_text)
            if parsed.get("location_key"):
                location_data = get_location_info(parsed["location_key"])
                location_key = parsed["location_key"]
    except (json.JSONDecodeError, TypeError):
        pass

    # If location detected/requested, let the LLM phrase the answer. WorldWideView resolves free-form map coordinates.
    if location_data and not engine_location:
        if map_request or not response_text:
            response_text = _build_llm_location_response(engine, user_input, location_data)
        else:
            loc_name = location_data["name"]
            loc_name_short = loc_name.split(",")[0].lower()
            engine_has_location = (
                loc_name.lower() in response_text.lower() or
                loc_name_short in response_text.lower()
            )
            if not engine_has_location:
                response_text = _build_llm_location_response(engine, user_input, location_data)
            elif location_data.get("landmark") and location_data["landmark"] not in response_text:
                response_text += f" Landmark: {location_data['landmark']}."
    elif map_request and location_query:
        response_text = f"Mencari {location_query} melalui WorldWideView. Peta akan diarahkan ke hasil terbaik."

    if not response_text:
        response_text = "Talos menerima pesanmu. Silakan lanjutkan."

    # Build TTS text (strip markdown/emojis for speech)
    tts_text = re.sub(r'\[.*?\]', '', response_text)
    tts_text = re.sub(r'[*_~`]', '', tts_text)
    tts_text = re.sub(
        r'[\U0001F300-\U0001F9FF\U00002700-\U000027BF\U0000FE00-\U0000FE0F]',
        '', tts_text
    )
    tts_text = tts_text.strip() or response_text

    response_data = {
        "response": response_text,
        "reply": response_text,
        "intent": result.get("intent", "CHAT"),
        "sentiment": _sentiment_type(result),
        "suggestions": result.get("suggestions", []),
        "action": "wwv_search" if map_request and location_query else None,
        "needs_map": bool(map_request),
        "location_query": location_query,
        "location": location_key,
        "location_data": location_data,
        "tts": tts_text,
    }

    # Save conversation to memory (fire-and-forget style, don't block response)
    try:
        if engine:
            engine.memory.save_conversation(
                user_input=user_input,
                response=response_text,
                topic=result.get("intent", "CHAT"),
                sentiment=_sentiment_type(result)
            )
            engine.memory.extract_and_store_facts(user_input, response_text)
    except Exception as e:
        logger.warning(f"Memory save error: {e}")

    return response_data


# ============================================================
# LOCATION ENDPOINTS
# ============================================================

@app.get("/api/locations")
async def get_all_locations():
    """Return all locations with 3D globe coordinates"""
    return {"locations": get_all_locations_3d(), "total": len(LOCATIONS)}


@app.get("/api/locations/{location_key}")
async def get_location_detail(location_key: str):
    """Get detail for a specific location"""
    data = get_location_info(location_key)
    if not data:
        return JSONResponse({"error": f"Lokasi '{location_key}' tidak ditemukan"}, status_code=404)
    return {"location": data}


@app.get("/api/locations/search/{query}")
async def search_locations_endpoint(query: str):
    """Search locations by name or country"""
    results = search_locations(query)
    return {"results": results, "total": len(results)}


@app.get("/api/locations/nearby")
async def get_nearby_locations(lat: float = 0, lon: float = 0, radius_km: float = 1000):
    """Find locations near given coordinates"""
    results = find_nearby(lat, lon, radius_km)
    return {"results": results, "total": len(results)}


@app.get("/api/locations/countries")
async def get_countries_endpoint():
    """Get list of all countries in the database"""
    countries = get_countries()
    return {"countries": countries, "total": len(countries)}


# ============================================================
# CHAT HISTORY & MEMORY ENDPOINTS
# ============================================================

@app.post("/chat/history")
async def get_chat_history(request: Request):
    try:
        data = await request.json()
    except Exception:
        data = {}
    limit = min(int(data.get("limit", 10)), 100)
    engine = get_engine()
    history = engine.memory.get_recent_conversations(limit)
    return {"history": history}


@app.post("/chat/search")
async def search_chat(request: Request):
    try:
        data = await request.json()
    except Exception:
        data = {}
    query = str(data.get("query", ""))[:200]
    engine = get_engine()
    results = engine.memory.search_conversations(query)
    return {"results": results}


# ============================================================
# SYSTEM STATUS
# ============================================================

@app.get("/system_status")
async def system_status():
    engine = get_engine()
    status = {
        "status": "Talos v5.0 Hologram Active",
        "version": "5.0",
        "user_name": engine.memory.get_user_name(),
        "interactions": engine.memory.data.get("interaction_count", 0),
        "model_loaded": engine.llm is not None,
        "total_notes": len(engine.memory.get_all_notes()),
        "total_conversations": engine.memory.get_all_conversations(),
        "cache_size": len(engine.response_cache),
        "turn_count": engine.context.turn_count,
        "locations_available": len(LOCATIONS),
    }
    try:
        import psutil
        status["cpu"] = psutil.cpu_percent()
        status["ram"] = psutil.virtual_memory().percent
        status["disk"] = psutil.disk_usage('/').percent
    except Exception:
        pass
    return status


# ============================================================
# FACTS ENDPOINTS
# ============================================================

@app.get("/api/facts")
async def get_facts():
    engine = get_engine()
    return {"facts": engine.memory.get_all_facts()}


@app.post("/api/facts")
async def add_fact(request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    engine = get_engine()
    engine.memory.add_fact(
        key=str(data.get("key", ""))[:200],
        value=str(data.get("value", ""))[:1000],
        category=str(data.get("category", "general"))[:50],
        confidence=float(data.get("confidence", 1.0)),
    )
    return {"message": "Fakta berhasil ditambahkan."}


@app.get("/api/facts/search")
async def search_facts(query: str = ""):
    engine = get_engine()
    results = engine.memory.search_facts(query[:200])
    return {"results": results}


@app.get("/api/facts/category/{category}")
async def get_facts_by_category(category: str):
    engine = get_engine()
    facts = engine.memory.get_facts_by_category(category)
    return {"facts": facts}


# ============================================================
# NOTES ENDPOINTS
# ============================================================

@app.post("/api/notes")
async def create_note(request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    engine = get_engine()
    note_id = engine.memory.add_note(
        title=str(data.get("title", "Untitled"))[:200],
        content=str(data.get("content", ""))[:5000],
        tags=str(data.get("tags", ""))[:200],
    )
    return {"note_id": note_id, "message": "Catatan berhasil dibuat."}


@app.get("/api/notes")
async def get_notes(tag: str = None):
    engine = get_engine()
    notes = engine.memory.get_notes(tag)
    return {"notes": notes}


@app.put("/api/notes/{note_id}")
async def update_note(note_id: int, request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    engine = get_engine()
    engine.memory.update_note(
        note_id=note_id,
        title=data.get("title"),
        content=data.get("content"),
        tags=data.get("tags"),
    )
    return {"message": "Catatan berhasil diperbarui."}


@app.delete("/api/notes/{note_id}")
async def delete_note(note_id: int):
    engine = get_engine()
    engine.memory.delete_note(note_id)
    return {"message": "Catatan berhasil dihapus."}


# ============================================================
# REMINDERS ENDPOINTS
# ============================================================

@app.get("/api/reminders")
async def check_reminders():
    engine = get_engine()
    reminders = engine.memory.get_pending_reminders()
    return {"reminders": reminders}


@app.get("/api/reminders/all")
async def get_all_reminders():
    engine = get_engine()
    reminders = engine.memory.get_all_reminders()
    return {"reminders": reminders}


@app.post("/api/reminders")
async def create_reminder(request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    engine = get_engine()
    reminder_id = engine.memory.add_reminder(
        message=str(data.get("message", ""))[:500],
        reminder_datetime=str(data.get("datetime", "")),
    )
    return {"reminder_id": reminder_id, "message": "Pengingat berhasil dibuat."}


@app.post("/api/reminders/{reminder_id}/done")
async def mark_reminder_done(reminder_id: int):
    engine = get_engine()
    engine.memory.mark_reminder_done(reminder_id)
    return {"message": "Pengingat ditandai selesai."}


@app.delete("/api/reminders/{reminder_id}")
async def delete_reminder(reminder_id: int):
    engine = get_engine()
    engine.memory.delete_reminder(reminder_id)
    return {"message": "Pengingat berhasil dihapus."}


# ============================================================
# PREFERENCES ENDPOINTS
# ============================================================

@app.post("/api/preferences")
async def update_preferences(request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    engine = get_engine()
    for key, value in data.items():
        engine.memory.update_preference(str(key)[:100], value)
    return {"message": "Preferensi berhasil diperbarui."}


@app.get("/api/preferences")
async def get_preferences():
    engine = get_engine()
    return {"preferences": engine.memory.data.get("preferences", {})}


# ============================================================
# ANALYTICS & SUMMARY
# ============================================================

@app.get("/api/analytics")
async def get_analytics():
    engine = get_engine()
    return {"analytics": engine.memory.get_analytics()}


@app.get("/api/summary")
async def get_daily_summary():
    engine = get_engine()
    summary = engine.memory.generate_daily_summary()
    if not summary:
        summary = engine.memory.get_summary()
    return {"summary": summary}


@app.get("/api/patterns")
async def get_patterns(pattern_type: str = None, min_frequency: int = 2):
    engine = get_engine()
    patterns = engine.memory.get_patterns(pattern_type, min_frequency)
    return {"patterns": patterns}


# ============================================================
# KNOWLEDGE ENDPOINTS
# ============================================================

@app.get("/api/knowledge/search")
async def search_knowledge(query: str = ""):
    engine = get_engine()
    results = engine.memory.search_knowledge(query[:200])
    return {"results": results}


@app.post("/api/knowledge")
async def add_knowledge(request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    engine = get_engine()
    engine.memory.add_knowledge(
        topic=str(data.get("topic", ""))[:200],
        content=str(data.get("content", ""))[:5000],
        source=str(data.get("source", "user"))[:50],
    )
    return {"message": "Pengetahuan berhasil ditambahkan."}


# ============================================================
# ENGINE CONTROL
# ============================================================

@app.post("/api/engine/reset")
async def reset_engine():
    engine = get_engine()
    msg = engine.reset_conversation()
    return {"message": msg}


@app.post("/api/engine/clear_cache")
async def clear_cache():
    engine = get_engine()
    engine.response_cache.clear()
    return {"message": "Cache dibersihkan."}


@app.get("/api/engine/stats")
async def get_engine_stats():
    engine = get_engine()
    context = engine.context.get_current_context()
    return {
        "stats": {
            "turn_count": context["turn_count"],
            "session_duration": context["session_duration"],
            "active_topics": context["active_topics"],
            "current_topic": context["current_topic"],
            "entity_memory": context["entity_memory"],
            "cache_size": len(engine.response_cache),
        }
    }


@app.get("/api/conversations/topic/{topic}")
async def get_conversations_by_topic(topic: str, limit: int = 10):
    engine = get_engine()
    conversations = engine.memory.get_conversations_by_topic(topic, min(limit, 50))
    return {"conversations": conversations}


@app.get("/api/conversation/summary")
async def get_conversation_summary():
    engine = get_engine()
    summary = engine.get_conversation_summary()
    return {"summary": summary}


@app.get("/api/learning/preferences")
async def get_learning_preferences():
    engine = get_engine()
    prefs = {}
    for category in ["response_style", "corrections", "topics"]:
        prefs[category] = engine.learning.get_top_preferences(category, 5)
    return {"preferences": prefs}


@app.post("/api/learning/feedback")
async def give_feedback(request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    engine = get_engine()
    score = float(data.get("score", 0.5))
    context = data.get("context", {})
    engine.learning.record_feedback(score, context)
    return {"message": "Feedback diterima. Terima kasih!"}


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "version": "5.0",
        "name": "Talos Hologram",
        "timestamp": datetime.datetime.now().isoformat(),
    }


if __name__ == "__main__":
    print("""
    +==========================================+
    |        TALOS v5.0 - HOLOGRAM             |
    |    AI Assistant with 3D Global Map       |
    |                                          |
    |    -> http://127.0.0.1:8000              |
    |    80+ Cities Worldwide                  |
    |    Text-to-Speech Enabled                |
    +==========================================+
    """)
    uvicorn.run(app, host="127.0.0.1", port=8000, workers=1, log_level="info")
