import os
import time
import datetime
import subprocess
import webbrowser
import json
import math
import random
import string
import socket
import platform
import re


class ActionSystem:
    """Sistem aksi modular untuk Talos v3.0"""

    def __init__(self):
        self.registered_plugins = {}
        self._register_core_actions()

    def _register_core_actions(self):
        self.registered_plugins = {
            "get_time": self.action_get_time,
            "get_date": self.action_get_date,
            "check_resources": self.action_check_resources,
            "system_info": self.action_system_info,
            "battery_status": self.action_battery_status,
            "system_alerts": self.action_system_alerts,
            "get_weather": self.action_get_weather,
            "open_app": self.action_open_app,
            "open_website": self.action_open_website,
            "search_web": self.action_search_web,
            "list_files": self.action_list_files,
            "read_file": self.action_read_file,
            "create_file": self.action_create_file,
            "open_folder": self.action_open_folder,
            "delete_file": self.action_delete_file,
            "search_files": self.action_search_files,
            "calculate": self.action_calculate,
            "convert_unit": self.action_convert_unit,
            "currency_convert": self.action_currency_convert,
            "screenshot": self.action_screenshot,
            "clipboard_copy": self.action_clipboard_copy,
            "clipboard_paste": self.action_clipboard_paste,
            "shutdown_timer": self.action_shutdown_timer,
            "cancel_shutdown": self.action_cancel_shutdown,
            "volume_set": self.action_volume_set,
            "lock_screen": self.action_lock_screen,
            "run_command": self.action_run_command,
            "generate_password": self.action_generate_password,
            "get_ip": self.action_get_ip,
            "tell_joke": self.action_tell_joke,
            "motivation": self.action_motivation,
            "random_fact": self.action_random_fact,
            "get_news": self.action_get_news,
            "translate": self.action_translate,
            "summarize": self.action_summarize,
            "pomodoro": self.action_pomodoro,
            "music_control": self.action_music_control,
        }

    def register_plugin(self, name, func):
        self.registered_plugins[name] = func

    def execute(self, action_dict):
        if not action_dict or not isinstance(action_dict, dict):
            return None
        action_type = action_dict.get("action")
        if not action_type:
            return None
        handler = self.registered_plugins.get(action_type)
        if handler:
            try:
                return handler(action_dict)
            except Exception as e:
                return f"Error executing {action_type}: {e}"
        return f"Aksi '{action_type}' tidak dikenal."

    # ========== TIME & DATE ==========
    def action_get_time(self, params):
        return f"Pukul {datetime.datetime.now().strftime('%H:%M:%S')}."

    def action_get_date(self, params):
        now = datetime.datetime.now()
        days = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        months = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
                  "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        return f"Hari {days[now.weekday()]}, {now.day} {months[now.month - 1]} {now.year}."

    # ========== SYSTEM MONITORING ==========
    def action_check_resources(self, params):
        import psutil
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/").percent
        return f"CPU: {cpu}% | RAM: {ram}% | Disk: {disk}%."

    def action_system_info(self, params):
        import psutil
        info = {
            "system": platform.system(),
            "release": platform.release(),
            "processor": platform.processor(),
            "cpu_count": psutil.cpu_count(),
            "ram_total": f"{psutil.virtual_memory().total / (1024**3):.1f} GB",
            "ram_available": f"{psutil.virtual_memory().available / (1024**3):.1f} GB",
            "hostname": platform.node(),
            "uptime": str(datetime.timedelta(seconds=int(time.time() - psutil.boot_time()))),
        }
        return json.dumps(info, indent=2)

    def action_battery_status(self, params):
        import psutil
        battery = psutil.sensors_battery()
        if battery:
            charging = "sedang diisi" if battery.power_plugged else "tidak diisi"
            return f"Baterai: {battery.percent}% ({charging})."
        return "Tidak ada informasi baterai."

    def action_system_alerts(self, params):
        import psutil
        alerts = []
        cpu = psutil.cpu_percent(interval=0.5)
        if cpu > 80:
            alerts.append(f"CPU tinggi: {cpu}%")
        ram = psutil.virtual_memory()
        if ram.percent > 85:
            alerts.append(f"RAM tinggi: {ram.percent}%")
        disk = psutil.disk_usage("/")
        if disk.percent > 90:
            alerts.append(f"Disk hampir penuh: {disk.percent}%")
        battery = psutil.sensors_battery()
        if battery and battery.percent < 20 and not battery.power_plugged:
            alerts.append(f"Baterai rendah: {battery.percent}%")
        if not alerts:
            return "Semua sistem dalam kondisi baik."
        return "\n".join(alerts)

    # ========== WEATHER ==========
    def action_get_weather(self, params):
        from urllib.request import urlopen
        try:
            lat = params.get("lat", "-6.2")
            lon = params.get("lon", "106.8")
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            with urlopen(url, timeout=5) as response:
                data = json.loads(response.read().decode())
            cw = data["current_weather"]
            temp = cw["temperature"]
            wind = cw["windspeed"]
            weather_code = cw.get("weathercode", 0)
            desc_map = {
                0: "Cerah", 1: "Sebagian Cerah", 2: "Berawan", 3: "Mendung",
                45: "Berkabut", 51: "Gerimis Ringan", 61: "Hujan Ringan",
                71: "Salju Ringan", 95: "Badai Petir",
            }
            desc = desc_map.get(weather_code, "Cuaca Normal")
            return f"Suhu {temp}°C, Angin {wind} km/jam, {desc}."
        except Exception as e:
            return f"Gagal mengambil data cuaca: {e}"

    # ========== APP & WEB CONTROL ==========
    def action_open_app(self, params):
        app = params.get("app", "").lower().strip()
        for filler in ["aplikasi ", "browser ", "program ", "app "]:
            app = app.replace(filler, "")
        app = app.strip()

        app_map = {
            "chrome": ["start", "chrome"],
            "firefox": ["start", "firefox"],
            "notepad": ["notepad.exe"],
            "calculator": ["calc.exe"],
            "kalkulator": ["calc.exe"],
            "cmd": ["cmd.exe"],
            "powershell": ["powershell.exe"],
            "explorer": ["explorer"],
            "task manager": ["taskmgr"],
            "control panel": ["control"],
            "paint": ["mspaint.exe"],
            "word": ["winword.exe"],
            "excel": ["excel.exe"],
            "vscode": ["code"],
            "spotify": ["start", "spotify"],
            "discord": ["start", "discord"],
            "whatsapp": ["start", "whatsapp"],
            "telegram": ["start", "telegram"],
            "slack": ["start", "slack"],
            "zoom": ["start", "zoom"],
            "outlook": ["outlook"],
            "edge": ["start", "msedge"],
            "brave": ["start", "brave"],
            "terminal": ["wt.exe"],
            "folder": ["explorer"],
        }

        web_apps = {
            "youtube": "https://youtube.com",
            "yutup": "https://youtube.com",
            "github": "https://github.com",
            "gmail": "https://mail.google.com",
            "google": "https://google.com",
            "twitter": "https://twitter.com",
            "facebook": "https://facebook.com",
            "instagram": "https://instagram.com",
            "tiktok": "https://tiktok.com",
            "reddit": "https://reddit.com",
            "chatgpt": "https://chat.openai.com",
            "whatsapp web": "https://web.whatsapp.com",
        }

        if app in web_apps:
            webbrowser.open(web_apps[app])
        elif app in app_map:
            subprocess.Popen(app_map[app], shell=False)
        else:
            # Validate: only allow alphanumeric and common chars
            if re.match(r'^[\w\.\-/\\:]+$', app):
                try:
                    subprocess.Popen(app, shell=False)
                except Exception:
                    return f"Aplikasi '{app}' tidak ditemukan."
            else:
                return f"Nama aplikasi tidak valid: '{app}'."
        return f"Membuka {app}."

    def action_open_website(self, params):
        url = params.get("url", "https://google.com")
        if not url.startswith("http"):
            url = "https://" + url
        # Basic URL validation
        if not re.match(r'^https?://[\w\.\-/]+', url):
            return f"URL tidak valid: {url}"
        webbrowser.open(url)
        return f"Membuka {url}."

    def action_search_web(self, params):
        query = params.get("query", "")
        engine = params.get("engine", "google")
        search_urls = {
            "google": f"https://www.google.com/search?q={query}",
            "youtube": f"https://www.youtube.com/results?search_query={query}",
            "bing": f"https://www.bing.com/search?q={query}",
            "duckduckgo": f"https://duckduckgo.com/?q={query}",
            "wikipedia": f"https://en.wikipedia.org/wiki/{query.replace(' ', '_')}",
        }
        url = search_urls.get(engine, search_urls["google"])
        webbrowser.open(url)
        return f"Mencari '{query}' di {engine.capitalize()}."

    # ========== FILE MANAGEMENT ==========
    def action_list_files(self, params):
        path = params.get("path", ".")
        try:
            files = os.listdir(path)
            file_list = []
            for f in files[:30]:
                full = os.path.join(path, f)
                if os.path.isdir(full):
                    file_list.append(f"[DIR] {f}")
                else:
                    size = os.path.getsize(full)
                    if size < 1024:
                        size_str = f"{size} B"
                    elif size < 1024**2:
                        size_str = f"{size / 1024:.1f} KB"
                    else:
                        size_str = f"{size / 1024**2:.1f} MB"
                    file_list.append(f"[FILE] {f} ({size_str})")
            return "\n".join(file_list) if file_list else "Folder kosong."
        except Exception as e:
            return f"Error: {e}"

    def action_read_file(self, params):
        path = params.get("path", "")
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read(2000)
            return f"Isi file {path}:\n{content}"
        except Exception as e:
            return f"Error membaca file: {e}"

    def action_create_file(self, params):
        path = params.get("path", "")
        content = params.get("content", "")
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"File {path} berhasil dibuat."
        except Exception as e:
            return f"Error: {e}"

    def action_open_folder(self, params):
        path = params.get("path", ".")
        try:
            os.startfile(path)
        except Exception:
            subprocess.Popen(["explorer", path])
        return f"Membuka folder {path}."

    def action_delete_file(self, params):
        path = params.get("path", "")
        try:
            if os.path.isfile(path):
                os.remove(path)
                return f"File {path} berhasil dihapus."
            elif os.path.isdir(path):
                os.rmdir(path)
                return f"Folder {path} berhasil dihapus."
            return f"Path {path} tidak ditemukan."
        except Exception as e:
            return f"Error: {e}"

    def action_search_files(self, params):
        query = params.get("query", "")
        path = params.get("path", ".")
        try:
            results = []
            for root, dirs, files in os.walk(path):
                for f in files:
                    if query.lower() in f.lower():
                        results.append(os.path.join(root, f))
                    if len(results) >= 20:
                        break
                if len(results) >= 20:
                    break
            if results:
                return "File ditemukan:\n" + "\n".join(results)
            return f"Tidak ada file dengan kata '{query}'."
        except Exception as e:
            return f"Error: {e}"

    # ========== CALCULATOR ==========
    def action_calculate(self, params):
        expression = params.get("expression", "")
        expr = expression.lower()
        expr = re.sub(r"akar\s+kuadrat\s+(?:dari\s+)?(\d+)", r"math.sqrt(\1)", expr)
        expr = re.sub(r"sqrt\s*\(?(\d+)\)?", r"math.sqrt(\1)", expr)
        expr = re.sub(r"sin\s*\(?(\d+)\)?", r"math.sin(math.radians(\1))", expr)
        expr = re.sub(r"cos\s*\(?(\d+)\)?", r"math.cos(math.radians(\1))", expr)
        expr = re.sub(r"tan\s*\(?(\d+)\)?", r"math.tan(math.radians(\1))", expr)
        expr = re.sub(r"(\d+)\s+pangkat\s+(\d+)", r"\1**\2", expr)
        expr = re.sub(r"(\d+)\s+kuadrat", r"\1**2", expr)
        expr = re.sub(r"(\d+)\s+kubik", r"\1**3", expr)
        expr = re.sub(r"\bdikali\b", "*", expr)
        expr = re.sub(r"\bdibagi\b", "/", expr)
        expr = re.sub(r"\bditambah\b", "+", expr)
        expr = re.sub(r"\bdikurangi\b", "-", expr)
        expr = re.sub(r"\bkali\b", "*", expr)
        expr = re.sub(r"\bbagi\b", "/", expr)
        expr = re.sub(r"\btambah\b", "+", expr)
        expr = re.sub(r"\bkurang\b", "-", expr)

        safe_expr = re.sub(r"[^0-9+\-*/.()%\s\w]", "", expr)
        if not safe_expr.strip():
            return "Ekspresi tidak valid."

        try:
            safe_globals = {"__builtins__": {}}
            safe_locals = {
                "abs": abs, "round": round, "int": int, "float": float,
                "math": math, "sqrt": math.sqrt, "sin": math.sin,
                "cos": math.cos, "tan": math.tan, "pi": math.pi,
                "radians": math.radians, "log": math.log, "log10": math.log10,
                "pow": pow,
            }
            result = eval(safe_expr, safe_globals, safe_locals)
            return f"Hasil: {expression} = {result}"
        except Exception as e:
            return f"Error: {e}"

    def action_convert_unit(self, params):
        value = params.get("value", 0)
        from_unit = params.get("from", "").lower()
        to_unit = params.get("to", "").lower()

        conversions = {
            ("km", "m"): lambda v: v * 1000,
            ("m", "km"): lambda v: v / 1000,
            ("m", "cm"): lambda v: v * 100,
            ("cm", "m"): lambda v: v / 100,
            ("inch", "cm"): lambda v: v * 2.54,
            ("cm", "inch"): lambda v: v / 2.54,
            ("kg", "g"): lambda v: v * 1000,
            ("g", "kg"): lambda v: v / 1000,
            ("kg", "lb"): lambda v: v * 2.20462,
            ("lb", "kg"): lambda v: v / 2.20462,
            ("c", "f"): lambda v: (v * 9 / 5) + 32,
            ("f", "c"): lambda v: (v - 32) * 5 / 9,
            ("gb", "mb"): lambda v: v * 1024,
            ("mb", "gb"): lambda v: v / 1024,
        }

        key = (from_unit, to_unit)
        if key in conversions:
            result = conversions[key](float(value))
            return f"{value} {from_unit} = {result:.2f} {to_unit}"
        return f"Konversi {from_unit} ke {to_unit} tidak tersedia."

    def action_currency_convert(self, params):
        amount = params.get("amount", 1)
        from_curr = params.get("from", "usd").lower()
        to_curr = params.get("to", "idr").lower()

        rates = {
            "usd": 1.0, "idr": 16000, "eur": 0.92, "gbp": 0.79,
            "myr": 4.68, "sgd": 1.35, "jpy": 150, "krw": 1320,
            "cny": 7.24, "aud": 1.53, "cad": 1.37, "chf": 0.88,
            "sar": 3.75, "aed": 3.67, "inr": 83.5, "php": 56.5,
            "thb": 36.2, "vnd": 25450, "try": 32.2, "brl": 5.12,
        }

        from_rate = rates.get(from_curr)
        to_rate = rates.get(to_curr)
        if from_rate and to_rate:
            usd_value = float(amount) / from_rate
            result = usd_value * to_rate
            return f"{amount} {from_curr.upper()} = {result:.2f} {to_curr.upper()}"
        return f"Konversi {from_curr} ke {to_curr} tidak tersedia."

    # ========== SCREENSHOT ==========
    def action_screenshot(self, params):
        try:
            import pyautogui
            base_dir = os.path.dirname(os.path.abspath(__file__))
            save_dir = os.path.join(base_dir, "screenshots")
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
            pyautogui.screenshot(save_path)
            return f"Screenshot disimpan di {save_path}."
        except ImportError:
            return "Fitur screenshot membutuhkan library 'pyautogui'."
        except Exception as e:
            return f"Error screenshot: {e}"

    # ========== CLIPBOARD ==========
    def action_clipboard_copy(self, params):
        try:
            import pyperclip
            pyperclip.copy(params.get("text", ""))
            return "Teks disalin ke clipboard."
        except Exception:
            return "Gagal menyalin ke clipboard."

    def action_clipboard_paste(self, params):
        try:
            import pyperclip
            text = pyperclip.paste()
            return f"Isi clipboard: {text[:200]}"
        except Exception:
            return "Gagal membaca clipboard."

    # ========== SYSTEM CONTROL ==========
    def action_shutdown_timer(self, params):
        seconds = int(params.get("seconds", 60))
        subprocess.run(["shutdown", "/s", "/t", str(seconds)], check=False)
        return f"Komputer akan dimatikan dalam {seconds} detik."

    def action_cancel_shutdown(self, params):
        subprocess.run(["shutdown", "/a"], check=False)
        return "Perintah shutdown dibatalkan."

    def action_volume_set(self, params):
        level = params.get("level", 50)
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            volume.SetMasterVolumeLevelScalar(level / 100, None)
            return f"Volume diatur ke {level}%."
        except ImportError:
            return "Fitur volume membutuhkan library 'pycaw'."
        except Exception as e:
            return f"Error: {e}"

    def action_lock_screen(self, params):
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=False)
        return "Layar dikunci."

    def action_run_command(self, params):
        cmd = params.get("cmd", "")
        if not cmd:
            return "Perintah kosong."
        # Whitelist safe commands only
        SAFE_COMMANDS = {"dir", "ls", "echo", "whoami", "hostname", "ipconfig", "ping", "date", "time", "ver"}
        cmd_base = cmd.split()[0].lower() if cmd.split() else ""
        if cmd_base not in SAFE_COMMANDS:
            return f"Perintah '{cmd_base}' tidak diizinkan untuk keamanan."
        try:
            result = subprocess.run(
                cmd.split(), shell=False, capture_output=True, text=True, timeout=10,
            )
            output = result.stdout[:500] if result.stdout else result.stderr[:500]
            return f"Output: {output}"
        except subprocess.TimeoutExpired:
            return "Perintah timeout (10 detik)."
        except Exception as e:
            return f"Error: {e}"

    # ========== UTILITY ==========
    def action_generate_password(self, params):
        length = min(int(params.get("length", 16)), 128)
        include_symbols = params.get("symbols", True)
        chars = string.ascii_letters + string.digits
        if include_symbols:
            chars += "!@#$%^&*"
        password = "".join(random.choice(chars) for _ in range(length))
        return f"Password: {password}"

    def action_get_ip(self, params):
        try:
            from urllib.request import urlopen
            with urlopen("https://api.ipify.org?format=json", timeout=5) as resp:
                data = json.loads(resp.read().decode())
            return f"IP Publik: {data['ip']}"
        except Exception:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            return f"IP Lokal: {local_ip}"

    def action_tell_joke(self, params):
        jokes = [
            "Kenapa komputer kedinginan? Karena AC-nya (Access Control) terbuka!",
            "Apa bedanya programmer dengan tukang parkir? Kalau tukang parkir bisa 'parkir', kalau programmer bisa 'parkir' juga... di kode!",
            "Kenapa ayam menyebrang jalan? Untuk sampai ke sisi lain!",
            "Apa yang dikatakan byte kepada bit? 'Kamu memang kecil, tapi berarti!'",
            "Kenapa programmer selalu bingung? Karena mereka selalu mencari 'bug' di mana-mana!",
            "Kenapa wifi susah diajak kompromi? Karena selalu 'disconnect'!",
        ]
        return random.choice(jokes)

    def action_motivation(self, params):
        quotes = [
            "'Kesuksesan bukanlah akhir, kegagalan bukanlah hal yang fatal. Yang terpenting adalah keberanian untuk melanjutkan.' - Winston Churchill",
            "'Satu-satunya cara untuk melakukan pekerjaan hebat adalah dengan mencintai apa yang kamu lakukan.' - Steve Jobs",
            "'Jangan menunggu. Waktu tidak akan pernah tepat.' - Napoleon Hill",
            "'Kreativitas adalah kecerdasan yang bersenang-senang.' - Albert Einstein",
            "'Orang yang sukses adalah orang yang bisa bangkit dari kegagalan tanpa kehilangan semangat.'",
            "'Setiap hari adalah kesempatan baru untuk menjadi lebih baik.'",
            "'Percayalah pada dirimu sendiri! Kamu lebih kuat dari yang kamu kira.'",
            "'Konsistensi lebih penting daripada intensitas. Lakukan sedikit demi sedikit setiap hari.'",
        ]
        return random.choice(quotes)

    def action_random_fact(self, params):
        facts = [
            "Otak manusia memiliki sekitar 86 miliar neuron.",
            "Ada lebih banyak pohon di Bumi daripada bintang di Bima Sakti.",
            "Kupu-kupu bisa merasakan rasa dengan kakinya.",
            "Air bisa mendidih dan membeku pada saat yang sama (triple point).",
            "Gurita memiliki 3 jantung dan darah berwarna biru.",
            "Bambu bisa tumbuh hingga 91 cm dalam sehari.",
            "Madu tidak pernah kadaluarsa.",
            "Gunung berapi terbesar di tata surya ada di Mars (Olympus Mons).",
            "Setiap tahun, bulan menjauh 3.8 cm dari Bumi.",
        ]
        return random.choice(facts)

    def action_get_news(self, params):
        try:
            from urllib.request import urlopen, Request
            url = "https://newsapi.org/v2/top-headlines?country=id&apiKey=demo"
            req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode())
            if data.get("status") == "ok":
                articles = data.get("articles", [])[:5]
                news_list = []
                for i, article in enumerate(articles, 1):
                    title = article.get("title", "No title")
                    source = article.get("source", {}).get("name", "Unknown")
                    news_list.append(f"{i}. {title} ({source})")
                return "Berita Terkini:\n" + "\n".join(news_list)
            return "Gagal mengambil berita."
        except Exception as e:
            return f"Gagal mengambil berita: {e}"

    def action_translate(self, params):
        text = params.get("text", "").lower()
        target_lang = params.get("target_lang", "inggris").lower()

        id_en = {
            "selamat pagi": "good morning", "selamat siang": "good afternoon",
            "selamat sore": "good evening", "selamat malam": "good night",
            "apa kabar": "how are you", "baik": "good", "buruk": "bad",
            "terima kasih": "thank you", "sama-sama": "you're welcome",
            "maaf": "sorry", "tolong": "please", "ya": "yes", "tidak": "no",
            "makan": "eat", "minum": "drink", "tidur": "sleep",
            "jalan": "walk", "lari": "run", "baca": "read", "tulis": "write",
            "besar": "big", "kecil": "small", "panas": "hot", "dingin": "cold",
            "baru": "new", "lama": "old", "murah": "cheap", "mahal": "expensive",
            "cepat": "fast", "lambat": "slow", "indah": "beautiful", "jelek": "ugly",
            "senang": "happy", "sedih": "sad", "marah": "angry", "takut": "afraid",
            "cinta": "love", "benci": "hate", "rumah": "house", "sekolah": "school",
        }

        en_id = {v: k for k, v in id_en.items()}

        if target_lang in ["inggris", "english", "en"]:
            result = id_en.get(text, text)
            return f"'{text}' dalam bahasa Inggris: '{result}'"
        elif target_lang in ["indonesia", "id"]:
            result = en_id.get(text, text)
            return f"'{text}' dalam bahasa Indonesia: '{result}'"
        else:
            return f"Terjemahan ke {target_lang} belum tersedia."

    def action_summarize(self, params):
        text = params.get("text", "")
        if len(text) <= 100:
            return text
        sentences = re.split(r"[.!?]+", text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        if len(sentences) <= 3:
            return text
        summary = sentences[0]
        if len(sentences) > 2:
            summary += ". " + sentences[-1]
        return f"Ringkasan: {summary}"

    def action_pomodoro(self, params):
        command = params.get("command", "start")
        duration = params.get("duration", 25)
        if command == "start":
            return f"Timer Pomodoro {duration} menit dimulai! Fokus bekerja."
        elif command == "stop":
            return "Timer Pomodoro dihentikan."
        elif command == "status":
            return "Timer Pomodoro sedang berjalan."
        return f"Perintah pomodoro '{command}' tidak dikenal."

    def action_music_control(self, params):
        command = params.get("command", "play")
        song = params.get("song", "")

        if command in ["play", "download"] and song:
            def download_and_play():
                base_dir = os.path.dirname(os.path.abspath(__file__))
                music_dir = os.path.join(base_dir, "music")
                os.makedirs(music_dir, exist_ok=True)
                output_template = os.path.join(music_dir, "%(title)s.%(ext)s")
                cmd = ["yt-dlp", f"ytsearch1:{song}", "-x", "--audio-format", "mp3", "-o", output_template]
                subprocess.run(cmd, capture_output=True, text=True)
                try:
                    files = [os.path.join(music_dir, f) for f in os.listdir(music_dir) if f.endswith(".mp3")]
                    if files and command == "play":
                        latest_file = max(files, key=os.path.getctime)
                        os.startfile(latest_file)
                except Exception:
                    pass

            import threading
            threading.Thread(target=download_and_play, daemon=True).start()
            if command == "play":
                return f"Mencari dan menyiapkan '{song}'. Pemutaran akan segera dimulai."
            else:
                return f"Mendownload '{song}'. Proses berjalan di latar belakang."

        elif command == "stop":
            for proc_name in ["wmplayer.exe", "Music.UI.exe", "vlc.exe"]:
                subprocess.run(["taskkill", "/f", "/im", proc_name], capture_output=True, check=False)
            return "Pemutaran musik telah dihentikan."
        elif command == "next":
            return "Fitur next track belum dikonfigurasi."
        elif command == "volume":
            return "Volume musik sistem disesuaikan."

        if not song and command in ["play", "download"]:
            return "Lagu apa yang ingin Anda putar?"
        return f"Perintah musik '{command}' tidak dikenal."


# Singleton instance
_action_system = ActionSystem()


def execute_action(action_dict):
    """Wrapper function untuk backward compatibility"""
    return _action_system.execute(action_dict)


def register_plugin(name, func):
    """Register custom plugin"""
    _action_system.register_plugin(name, func)
