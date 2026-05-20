# Talos AI

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Web%20API-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Local LLM](https://img.shields.io/badge/LLM-GGUF%20Local-111827?style=for-the-badge)
![WorldWideView](https://img.shields.io/badge/WorldWideView-Bundled-00ffff?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Talos AI** adalah asisten AI lokal berbasis Python untuk percakapan, otomasi desktop, memori jangka panjang, dan visualisasi lokasi dengan antarmuka web. Talos bisa berjalan tanpa model, memakai model GGUF lokal, atau memakai external API seperti 9Router, NVIDIA NIM, Gemini, Anthropic Claude, OpenRouter, LM Studio, llama.cpp, dan gateway OpenAI-compatible lain.

## Kenapa Talos?

- **Local-first**: data percakapan, memori, dan model tetap berada di mesin sendiri.
- **API-flexible**: satu konfigurasi untuk OpenAI-compatible API, NVIDIA NIM, Gemini, dan Anthropic.
- **Web + CLI**: gunakan Talos dari browser atau terminal.
- **Memori persisten**: simpan riwayat, catatan, preferensi, pengingat, dan pengetahuan lokal.
- **Intent engine**: klasifikasi perintah untuk kalkulasi, sistem, web, lokasi, catatan, dan percakapan umum.
- **WorldWideView bundled**: companion app geospatial sudah ikut dalam repo.
- **Bahasa Indonesia friendly**: prompt, contoh, dan respons utama disiapkan untuk penggunaan Bahasa Indonesia.

## Fitur Utama

### AI Assistant

- Multi-turn conversation dengan context tracking.
- Personality adaptation dan response style yang dapat dipelajari.
- Sentiment detection, entity extraction, dan proactive suggestions.
- Fallback rule-based saat model GGUF atau external API belum tersedia.

### Memory & Productivity

- SQLite memory untuk percakapan, facts, notes, reminders, analytics, dan daily summary.
- JSON memory untuk profil dan preferensi user.
- Password generator, kalkulator, konversi unit, pomodoro, clipboard, dan reminder.

### System Control

- Cek CPU, RAM, disk, baterai, IP, dan informasi sistem.
- Buka aplikasi lokal atau website.
- Screenshot, lock screen, shutdown/cancel shutdown.
- Shell runner terbatas untuk command utilitas yang diizinkan.

### Web & Map

- FastAPI web interface.
- Endpoint chat dan management API.
- Pencarian lokasi berbasis database lokal.
- Integrasi WorldWideView via `WORLDWIDEVIEW_URL`.
- First-run setup untuk `worldwideview/.env.local`.

## Struktur Proyek

```text
Talos/
|-- server.py                 # FastAPI web server dan API Talos
|-- main.py                   # Entry point CLI / server mode
|-- enhanced_engine.py        # Enhanced Talos engine
|-- jarvis_core.py            # Reasoning, task, insight, dan monitor core
|-- memory.py                 # SQLite + JSON memory layer
|-- actions.py                # Desktop/system actions
|-- locations.py              # Database lokasi global
|-- talos/                    # Modular Talos package
|   |-- config/               # Settings dari environment variables
|   |-- core/                 # LLM engine, persona, router, prompt
|   |-- input/                # CLI, voice, file reader
|   |-- memory/               # Short-term, long-term, vector store
|   |-- modules/              # Web, system, productivity, cybersec modules
|   `-- output/               # Renderer, TTS, web UI helpers
|-- static/                   # Frontend assets
|-- templates/                # Jinja templates
|-- models/                   # Local GGUF models, ignored by git
`-- worldwideview/            # Bundled geospatial companion app
```

## Quick Start

### 1. Clone repository

```bash
git clone https://github.com/<your-username>/talos-ai.git
cd talos-ai
```

### 2. Buat virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Konfigurasi environment

```bash
cp .env.example .env
```

Edit `.env` sesuai mesin kamu. `.env`, database memori, model GGUF, dan `worldwideview/.env.local` tidak dipush ke GitHub.

### 4. Jalankan Talos

```bash
python server.py
```

Buka:

```text
http://127.0.0.1:8000
```

CLI:

```bash
python main.py
```

Server mode dari entry point utama:

```bash
python main.py --server
```

## Model GGUF

Model GGUF **tidak disertakan dalam repository** karena ukurannya besar dan lisensinya mengikuti sumber model masing-masing.

Letakkan file model di folder `models/`, misalnya:

```text
models/
`-- tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf
```

Atur path model lewat environment variable:

```bash
TALOS_MODEL_PATH=./models/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf
```

Contoh model yang pernah dipakai saat development:

- `tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf`
- `qwen1_5-4b-chat-q4_k_m.gguf`

Jika model tidak ditemukan, Talos tetap bisa berjalan dengan fallback rule-based untuk fitur dasar.

## External API Providers

Talos bisa memakai external API sebelum fallback ke GGUF lokal. Urutan runtime:

1. External API jika `TALOS_API_BASE_URL` dan API key tersedia.
2. Local GGUF jika `TALOS_MODEL_PATH` menunjuk file model.
3. Rule-based mode jika keduanya tidak tersedia.

Supported provider mode:

| Provider | `TALOS_API_PROVIDER` | Protocol |
| --- | --- | --- |
| 9Router, OpenAI, OpenRouter, LM Studio, llama.cpp, vLLM | `openai-compatible` | `/v1/chat/completions` |
| NVIDIA NIM | `nvidia` | OpenAI-compatible `/v1/chat/completions` |
| Gemini API | `gemini` | Google OpenAI-compatible endpoint |
| Anthropic Claude | `anthropic` | Anthropic Messages API `/v1/messages` |
| Custom gateway | `openai-compatible` | Configurable path/header |

### 9Router Lokal

```bash
TALOS_API_PROVIDER=openai-compatible
TALOS_API_BASE_URL=http://127.0.0.1:20128/v1
TALOS_API_MODEL=cf/@cf/meta/llama-3.2-1b-instruct
TALOS_API_KEY=isi_di_file_env_lokal_saja
```

### NVIDIA NIM

```bash
TALOS_API_PROVIDER=nvidia
TALOS_API_BASE_URL=https://integrate.api.nvidia.com/v1
TALOS_API_MODEL=meta/llama-3.1-8b-instruct
NVIDIA_NIM_API_KEY=isi_di_file_env_lokal_saja
```

Untuk self-hosted NIM, ganti `TALOS_API_BASE_URL` ke endpoint container kamu, misalnya:

```bash
TALOS_API_BASE_URL=http://127.0.0.1:8000/v1
```

### Gemini

```bash
TALOS_API_PROVIDER=gemini
TALOS_API_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai
TALOS_API_MODEL=gemini-3.5-flash
GEMINI_API_KEY=isi_di_file_env_lokal_saja
```

### Anthropic Claude

```bash
TALOS_API_PROVIDER=anthropic
TALOS_API_BASE_URL=https://api.anthropic.com/v1
TALOS_API_MODEL=claude-sonnet-4-5
ANTHROPIC_API_KEY=isi_di_file_env_lokal_saja
TALOS_ANTHROPIC_VERSION=2023-06-01
```

### Custom API Gateway

Untuk gateway lain yang OpenAI-compatible:

```bash
TALOS_API_PROVIDER=openai-compatible
TALOS_API_BASE_URL=https://gateway.example.com/v1
TALOS_API_CHAT_PATH=chat/completions
TALOS_API_MODEL=nama-model
TALOS_API_KEY=isi_di_file_env_lokal_saja
```

Jika gateway memakai header non-standar:

```bash
TALOS_API_AUTH_HEADER=x-api-key
TALOS_API_AUTH_SCHEME=none
TALOS_API_EXTRA_HEADERS={"HTTP-Referer":"http://localhost","X-Title":"Talos"}
```

Referensi resmi:

- Google Gemini OpenAI compatibility: https://ai.google.dev/gemini-api/docs/openai
- NVIDIA NIM chat completions: https://docs.api.nvidia.com/nim/reference/create_chat_completion_v1_chat_completions_post-4
- Anthropic Messages API: https://platform.claude.com/docs/en/build-with-claude/working-with-messages

## Environment Variables

| Variable | Default | Keterangan |
| --- | --- | --- |
| `TALOS_MODEL_PATH` | `./models/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf` | Path model GGUF lokal |
| `TALOS_DB_PATH` | `./talos_memory.db` | SQLite memory database |
| `TALOS_MEMORY_PATH` | `./user_memory.json` | JSON memory profile |
| `TALOS_TEMPLATES_DIR` | `./templates` | Folder template Jinja |
| `TALOS_API_PROVIDER` | `auto` | `openai-compatible`, `nvidia`, `gemini`, atau `anthropic` |
| `TALOS_API_BASE_URL` | provider default / empty | Base URL API |
| `TALOS_API_MODEL` | provider default | Model API |
| `TALOS_API_KEY` | empty | API key generic, simpan hanya di `.env` |
| `TALOS_API_TIMEOUT` | `60` | Timeout request API dalam detik |
| `TALOS_API_TEMPERATURE` | `0.7` | Sampling temperature untuk API |
| `TALOS_API_TOP_P` | `0.9` | Top-p untuk OpenAI-compatible API |
| `TALOS_API_CHAT_PATH` | `chat/completions` | Path chat untuk OpenAI-compatible gateway |
| `TALOS_API_MESSAGES_PATH` | `messages` | Path messages untuk Anthropic-compatible gateway |
| `TALOS_API_AUTH_HEADER` | `Authorization` | Override nama header auth untuk custom gateway |
| `TALOS_API_AUTH_SCHEME` | `Bearer` | Override scheme auth; pakai `none` untuk raw key |
| `TALOS_API_EXTRA_HEADERS` | empty | JSON object untuk header tambahan |
| `TALOS_ANTHROPIC_VERSION` | `2023-06-01` | Header versi Anthropic |
| `OPENAI_API_KEY` | empty | Alias key untuk OpenAI-compatible |
| `NVIDIA_NIM_API_KEY` | empty | Alias key untuk NVIDIA NIM |
| `GEMINI_API_KEY` | empty | Alias key untuk Gemini |
| `ANTHROPIC_API_KEY` | empty | Alias key untuk Anthropic |
| `TALOS_N_CTX` | `2048` | Context window LLM |
| `TALOS_N_THREADS` | `4` | Jumlah thread inferensi |
| `TALOS_MAX_TOKENS` | `128` | Token maksimum per respons |
| `TALOS_TEMPERATURE` | `0.7` | Sampling temperature untuk GGUF |
| `TALOS_TOP_P` | `0.9` | Top-p sampling untuk GGUF |
| `TALOS_SERVER_HOST` | `0.0.0.0` | Host untuk `main.py --server` |
| `TALOS_SERVER_PORT` | `5000` | Port untuk `main.py --server` |
| `TALOS_CORS_ORIGINS` | `*` | Comma-separated allowed origins |
| `WORLDWIDEVIEW_URL` | `http://127.0.0.1:3000/talos` | URL viewport WorldWideView |

## WorldWideView Bundle

Project ini menyertakan `worldwideview/` sebagai companion app geospatial. Talos akan mencoba memuat viewer dari:

```text
http://127.0.0.1:3000/talos
```

Saat Talos dibuka pertama kali, UI akan mengecek status WorldWideView. Jika env belum siap atau viewer belum online, Talos menampilkan setup dialog untuk membuat:

```text
worldwideview/.env.local
```

File tersebut berisi `DATABASE_URL`, `AUTH_SECRET`, dan token map opsional. File ini sengaja di-ignore dan tidak boleh dipush.

Untuk menjalankan viewer:

```bash
cd worldwideview
pnpm install
pnpm dev
```

## API Ringkas

| Method | Endpoint | Fungsi |
| --- | --- | --- |
| `GET` | `/` | Web UI Talos |
| `GET` | `/health` | Health check |
| `POST` | `/chat` / `/api/chat` | Chat dengan Talos |
| `GET` | `/api/worldwideview/setup-status` | Cek status setup WorldWideView |
| `POST` | `/api/worldwideview/setup` | Buat/update `worldwideview/.env.local` |
| `GET` | `/api/facts` | Ambil facts |
| `POST` | `/api/facts` | Tambah fact |
| `GET` | `/api/notes` | Ambil notes |
| `POST` | `/api/notes` | Tambah note |
| `GET` | `/api/reminders` | Ambil reminder aktif |
| `POST` | `/api/reminders` | Buat reminder |
| `GET` | `/api/analytics` | Statistik penggunaan |
| `POST` | `/api/engine/reset` | Reset context engine |
| `GET` | `/api/engine/stats` | Statistik engine |

## Contoh Interaksi

```text
User: Halo Talos
Talos: Halo. Saya siap membantu.

User: Hitung 25 * 4 + 10
Talos: Hasil: 110

User: Tampilkan peta Jakarta
Talos: Peta diarahkan ke Jakarta, Indonesia. Koordinat: -6.2088, 106.8456.

User: Buat catatan: cek server jam 9 malam
Talos: Catatan berhasil disimpan.
```

## Development

Jalankan smoke test import:

```bash
python test_import.py
```

Jalankan prompt/system test:

```bash
python test_system_prompt.py
```

Stress test tersedia untuk evaluasi lokal:

```bash
python stress_test.py
python stress_test_extreme.py
python stress_test_ultimate.py
python stress_test_ultra.py
```

## Keamanan Repository

Repository ini sengaja mengabaikan file lokal sensitif dan besar:

- `.env`, `.env.local`, dan semua varian environment lokal.
- `worldwideview/.env.local`.
- Database memori seperti `talos_memory.db`, `*.db-wal`, `*.db-shm`.
- `user_memory.json` dan file memory runtime lain.
- Model lokal `*.gguf`, `*.bin`, `*.safetensors`, `*.pt`, `*.pth`.
- Log runtime, cache Python, virtualenv, `node_modules`, `.next`, dan build artifacts.

Sebelum push, jalankan:

```bash
git status
git diff --cached
```

Pastikan tidak ada credential, token, file `.env`, database pribadi, model besar, `node_modules`, atau `.next` yang masuk commit.

## Roadmap

- Plugin system untuk skill Talos.
- UI memory browser.
- Better model preset management.
- Voice pipeline yang lebih stabil.
- Hardening API auth untuk deployment publik.
- Dokumentasi integrasi WorldWideView yang lebih lengkap.

## Kontribusi

Pull request, issue, dan ide fitur sangat diterima. Untuk kontribusi besar, buka issue terlebih dahulu agar arah implementasi jelas.

## License

MIT License. Lihat file `LICENSE` jika tersedia, atau gunakan lisensi MIT standar untuk distribusi project ini.
