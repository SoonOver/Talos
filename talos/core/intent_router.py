"""
Intent Router - Layer 2
========================
Intent classification & routing system.
Menggunakan pattern matching untuk mengklasifikasikan intent user
dan merouting ke modul yang tepat.
"""

import re
from typing import Dict, List, Optional, Tuple


class IntentRouter:
    """
    Intent classification menggunakan pattern matching.
    Mendukung multi-intent detection, follow-up detection,
    dan entity extraction.
    """
    
    def __init__(self):
        self.intent_patterns = self._build_intent_patterns()
        self.last_intent = None
        self.last_entities = {}
        self.consecutive_same_intent = 0
    
    def _build_intent_patterns(self) -> Dict:
        """Build comprehensive intent classification patterns"""
        return {
            # GREETINGS
            "greeting": {
                "patterns": [
                    r"\b(halo|hai|hey|hi|helo|selamat\s+\w+|pagi|siang|sore|malam)\b",
                    r"\b(apa\s+kabar|gimana\s+kabar|how\s+are\s+you)\b",
                    r"\b(assalamualaikum|assalam|salam)\b",
                ],
                "priority": 1
            },
            # TIME
            "get_time": {
                "patterns": [
                    r"\b(jam\s+berapa|waktu|pukul)\b",
                    r"\b(tunjukkan\s+waktu|lihat\s+jam)\b",
                ],
                "priority": 5
            },
            # DATE
            "get_date": {
                "patterns": [
                    r"\b(tanggal|hari\s+ini|sekarang|hari\s+apa)\b",
                    r"\b(bulan|tahun)\s+(ini|sekarang|saat\s+ini)\b",
                ],
                "priority": 5
            },
            # WEATHER
            "get_weather": {
                "patterns": [
                    r"\b(cuaca|suhu|panas|dingin|hujan|berawan)\b",
                    r"\b(berapa\s+suhu|temperatur|prediksi\s+cuaca|prakiraan\s+cuaca)\b",
                ],
                "priority": 4
            },
            # SYSTEM RESOURCES
            "check_resources": {
                "patterns": [
                    r"\b(cpu|ram|memory|prosesor|resource|kinerja|performa)\b",
                    r"\b(status\s+sistem|sistem\s+status|kesehatan\s+sistem)\b",
                ],
                "priority": 4
            },
            # OPEN APP
            "open_app": {
                "patterns": [
                    r"\b(buka|jalankan|start|open|launch)\s+(\w+)",
                    r"\b(tolong\s+buka|mohon\s+buka)\s+(\w+)",
                ],
                "priority": 5
            },
            # SEARCH WEB
            "search_web": {
                "patterns": [
                    r"\b(cari|search|google|googling|mencari)\s+(.+?)$",
                    r"\b(tolong\s+cari|mohon\s+cari)\s+(.+?)$",
                ],
                "priority": 5
            },
            # CALCULATE
            "calculate": {
                "patterns": [
                    r"\b(hitung|kalkulasi|berapa\s+hasil)\s+(.+?)$",
                    r"^[-\d\s+\-*/.()%]+$",
                ],
                "priority": 5
            },
            # NOTES
            "add_note": {
                "patterns": [
                    r"\b(catat|simpan\s+catatan|buat\s+catatan|note)\s+(.+?)$",
                    r"\b(ingatkan\s+aku|tolong\s+catat)\s+(.+?)$",
                ],
                "priority": 4
            },
            # REMINDER
            "set_reminder": {
                "patterns": [
                    r"\b(ingatkan|remind|alarm|pengingat)\s+(.+?)(\d+|nanti|besok|lusa)",
                    r"\b(set\s+reminder|buat\s+pengingat)\s+(.+?)$",
                ],
                "priority": 4
            },
            # SHUTDOWN
            "shutdown": {
                "patterns": [
                    r"\b(matikan|shutdown|turn\s+off|padamkan)\s+(komputer|pc|laptop|sistem)",
                    r"\b(tidurkan|sleep|hibernate)\s+(komputer|pc|laptop)",
                ],
                "priority": 5
            },
            # CANCEL SHUTDOWN
            "cancel_shutdown": {
                "patterns": [
                    r"\b(batal|batalkan|cancel)\s+(shutdown|matikan|padamkan)",
                    r"\b(jangan\s+jadi|urungkan)\s+(shutdown|matikan)",
                ],
                "priority": 5
            },
            # SCREENSHOT
            "screenshot": {
                "patterns": [
                    r"\b(screenshot|screenshot|tangkap\s+layar|ss)\b",
                    r"\b(foto\s+layar|capture\s+screen|screen\s+capture)\b",
                ],
                "priority": 4
            },
            # FILE MANAGEMENT
            "list_files": {
                "patterns": [
                    r"\b(daftar\s+file|list\s+file|tampilkan\s+file|file\s+apa)\b",
                    r"\b(isi\s+folder|lihat\s+folder|browse)\b",
                ],
                "priority": 4
            },
            # WHO ARE YOU
            "who_are_you": {
                "patterns": [
                    r"\b(siapa\s+kamu|siapa\s+talos|kamu\s+siapa)\b",
                    r"\b(perkenalkan\s+diri|ceritakan\s+tentangmu|about\s+you)\b",
                ],
                "priority": 3
            },
            # USER NAME
            "set_name": {
                "patterns": [
                    r"\b(nama\s+saya|panggil\s+aku|namaku)\s+(\w+)",
                    r"\b(aku|saya)\s+(bernama|dipanggil)\s+(\w+)",
                ],
                "priority": 3
            },
            # HELP
            "help": {
                "patterns": [
                    r"\b(bantuan|help|tolong|command|perintah)\b",
                    r"\b(apa\s+saja\s+yang\s+kamu\s+bisa|fitur|kemampuan)\b",
                ],
                "priority": 2
            },
            # LOCK SCREEN
            "lock_screen": {
                "patterns": [
                    r"\b(kunci\s+layar|lock\s+screen|kunci\s+komputer)\b",
                ],
                "priority": 5
            },
            # GENERATE PASSWORD
            "generate_password": {
                "patterns": [
                    r"\b(buat\s+password|generate\s+password|password\s+baru)\b",
                    r"\b(buat\s+sandi|sandi\s+baru|random\s+password)\b",
                ],
                "priority": 4
            },
            # IP ADDRESS
            "get_ip": {
                "patterns": [
                    r"\b(ip\s+address|ip\s+saya|alamat\s+ip)\b",
                    r"\b(ip\s+public|ip\s+lokal|my\s+ip)\b",
                ],
                "priority": 4
            },
            # NEWS
            "get_news": {
                "patterns": [
                    r"\b(berita|news|kabar\s+terbaru|headline|info\s+terkini)\b",
                    r"\b(apa\s+berita|berita\s+apa|berita\s+hari\s+ini)\b",
                ],
                "priority": 4
            },
            # JOKES
            "tell_joke": {
                "patterns": [
                    r"\b(joke|lelucon|lawak|humor|lucu|cerita\s+lucu)\b",
                    r"\b(buat\s+saya\s+tertawa|hibur\s+saya)\b",
                ],
                "priority": 3
            },
            # MOTIVATION
            "motivation": {
                "patterns": [
                    r"\b(motivasi|semangat|inspirasi|kata\s+mutiara|quotes|kata\s+bijak)\b",
                    r"\b(beri\s+saya\s+semangat|motivasi\s+saya)\b",
                ],
                "priority": 3
            },
            # TRANSLATE
            "translate": {
                "patterns": [
                    r"\b(translate|terjemahkan|artikan|ubah\s+ke)\s+(.+?)$",
                    r"\b(terjemah|alih\s+bahasa)\s+(.+?)$",
                ],
                "priority": 4
            },
            # CURRENCY CONVERT
            "currency_convert": {
                "patterns": [
                    r"\b(konversi\s+mata\s+uang|tukar\s+mata\s+uang|currency|kurs)\b",
                    r"\b(berapa\s+(rp|usd|eur|gbp|idr|myr|sgd)\s+(?:ke\s+)?(rp|usd|eur|gbp|idr|myr|sgd))\b",
                ],
                "priority": 4
            },
            # UNIT CONVERT
            "convert_unit": {
                "patterns": [
                    r"\b(konversi|convert)\s+(\d+)\s*(\w+)\s*(?:ke|to)\s*(\w+)",
                    r"\b(ubah\s+satuan|tukar\s+satuan)\b",
                ],
                "priority": 4
            },
            # POMODORO TIMER
            "pomodoro": {
                "patterns": [
                    r"\b(pomodoro|timer\s+belajar|fokus\s+mode)\b",
                    r"\b(mulai\s+pomodoro|set\s+pomodoro)\b",
                ],
                "priority": 4
            },
            # MUSIC CONTROL
            "music_control": {
                "patterns": [
                    r"\b(putar\s+musik|musik|lagu|playlist|song)\b",
                    r"\b(berhenti\s+musik|stop\s+musik|next\s+lagu|volume\s+musik)\b",
                ],
                "priority": 4
            },
            # SYSTEM ALERTS
            "system_alerts": {
                "patterns": [
                    r"\b(alert|notifikasi|peringatan|monitor\s+sistem)\b",
                    r"\b(cek\s+alert|lihat\s+notifikasi|notifikasi\s+sistem)\b",
                ],
                "priority": 3
            },
            # SUMMARIZE TEXT
            "summarize": {
                "patterns": [
                    r"\b(ringkas|summarize|rangkum|kesimpulan)\s+(.+?)$",
                    r"\b(buat\s+ringkasan|ringkasan\s+dari)\s+(.+?)$",
                ],
                "priority": 4
            },
            # RANDOM FACTS
            "random_fact": {
                "patterns": [
                    r"\b(fakta\s+unik|trivia|fakta\s+menarik|tahukah\s+kamu)\b",
                    r"\b(fakta\s+random|interesting\s+fact|did\s+you\s+know)\b",
                ],
                "priority": 3
            },
            # CONVERSATION / CHITCHAT
            "conversation": {
                "patterns": [
                    r"\b(apa\s+pendapat|bagaimana\s+menurutmu|pendapatmu)\b",
                    r"\b(cerita|ceritakan|dongeng|kisah)\b",
                    r"\b(terima\s+kasih|makasih|thanks|thank\s+you)\b",
                    r"\b(maaf|sorry|my\s+bad)\b",
                ],
                "priority": 1
            },
            # GOODBYE
            "goodbye": {
                "patterns": [
                    r"\b(selamat\s+tinggal|dadah|bye|goodbye|sampai\s+jumpa)\b",
                    r"\b(sampai\s+nanti|see\s+you|daah|dah)\b",
                ],
                "priority": 2
            },
            # BATTERY STATUS
            "battery_status": {
                "patterns": [
                    r"\b(baterai|battery|daya\s+baterai|persen\s+baterai)\b",
                    r"\b(cek\s+baterai|status\s+baterai|battery\s+status)\b",
                ],
                "priority": 4
            },
            # SYSTEM INFO
            "system_info": {
                "patterns": [
                    r"\b(info\s+sistem|spek|spesifikasi|specs)\b",
                    r"\b(lihat\s+spesifikasi|cek\s+spesifikasi|system\s+info)\b",
                ],
                "priority": 4
            },
            # CLIPBOARD
            "clipboard": {
                "patterns": [
                    r"\b(clipboard|clipboard|papan\s+klip|salinan)\b",
                ],
                "priority": 4
            },
            # VOLUME CONTROL
            "volume_control": {
                "patterns": [
                    r"\b(volume|suara|sound|keras|pelan)\s+(\d+|naik|turun|mute|bisukan)",
                    r"\b(set\s+volume|atur\s+volume|kontrol\s+volume)\b",
                ],
                "priority": 4
            },
            # OPEN WEBSITE
            "open_website": {
                "patterns": [
                    r"\b(buka\s+website|buka\s+situs|open\s+site)\s+(.+?)$",
                    r"\b(buka\s+https?://|buka\s+www\.)\s*(.+?)$",
                ],
                "priority": 5
            },
            # SEARCH FILES
            "search_files": {
                "patterns": [
                    r"\b(cari\s+file|search\s+file|temukan\s+file)\s+(.+?)$",
                    r"\b(file\s+apa\s+yang|dimana\s+file)\s+(.+?)$",
                ],
                "priority": 4
            },
            # CREATE FILE
            "create_file": {
                "patterns": [
                    r"\b(buat\s+file|create\s+file|file\s+baru)\s+(.+?)$",
                ],
                "priority": 4
            },
            # RUN COMMAND
            "run_command": {
                "patterns": [
                    r"\b(jalankan\s+perintah|run\s+command|exec)\s+(.+?)$",
                    r"\b(tolong\s+jalankan|mohon\s+jalankan)\s+(.+?)$",
                ],
                "priority": 5
            },
            # DAILY SUMMARY
            "daily_summary": {
                "patterns": [
                    r"\b(ringkasan\s+hari\s+ini|daily\s+summary|rangkuman\s+hari)\b",
                    r"\b(apa\s+yang\s+terjadi\s+hari\s+ini|aktivitas\s+hari\s+ini)\b",
                ],
                "priority": 3
            },
            # SEARCH CONVERSATION
            "search_conversation": {
                "patterns": [
                    r"\b(cari\s+percakapan|search\s+conversation|cek\s+riwayat)\s+(.+?)$",
                ],
                "priority": 3
            },
            # FEEDBACK
            "feedback": {
                "patterns": [
                    r"\b(rating|feedback|penilaian|nilai)\s+(\d+)",
                    r"\b(beri\s+feedback|feedback\s+saya|kritik\s+dan\s+saran)\b",
                ],
                "priority": 3
            },
            # TEACH / KNOWLEDGE
            "teach": {
                "patterns": [
                    r"\b(ajari|ajarkan|belajarlah|learn|teach)\s+(.+?)$",
                    r"\b(ingat\s+ini|catat\s+pengetahuan|simpan\s+ilmu)\s+(.+?)$",
                ],
                "priority": 3
            },
            # FOLLOW-UP DETECTION
            "follow_up": {
                "patterns": [
                    r"^(dan|lalu|terus|trus|selanjutnya|next|again|lagi)\b",
                    r"^(bagaimana\s+dengan|kalau\s+yang|yang\s+itu|itu\s+td|tadi)\b",
                ],
                "priority": 1
            },
        }
    
    def classify(self, text: str) -> str:
        """Classify user intent using pattern matching"""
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
        if "follow_up" in scores and self.last_intent:
            return self.last_intent  # Continue last intent
        
        # Return the intent with highest score
        best_intent = max(scores, key=scores.get)
        
        # Track context
        if best_intent == self.last_intent:
            self.consecutive_same_intent += 1
        else:
            self.consecutive_same_intent = 0
        self.last_intent = best_intent
        
        return best_intent
    
    def detect_multi_intent(self, text: str) -> Optional[List[str]]:
        """Detect if user has multiple intents in one message"""
        text_lower = text.lower()
        
        compound_patterns = [
            (r"(?:buka|jalankan)\s+(\w+).*?(?:dan|juga)\s+(?:buka|jalankan)\s+(\w+)", ["open_app", "open_app"]),
            (r"(?:jam|waktu).*?(?:dan|juga).*?(?:tanggal|hari)", ["get_time", "get_date"]),
            (r"(?:cpu|ram).*?(?:dan|juga).*?(?:disk|storage)", ["check_resources", "check_resources"]),
        ]
        
        for pattern, intents in compound_patterns:
            if re.search(pattern, text_lower):
                return intents
        
        return None
    
    def extract_entities(self, text: str, intent: str) -> Dict:
        """Extract relevant entities based on intent"""
        text_lower = text.lower()
        entities = {}
        
        if intent == "open_app":
            match = re.search(r"(?:buka|jalankan|start|open|launch|tolong\s+buka|mohon\s+buka)\s+(\w+(?:\s+\w+)?)", text_lower)
            if match:
                entities["app_name"] = match.group(1)
        
        elif intent == "search_web":
            match = re.search(r"(?:cari|search|google|mencari|tolong\s+cari|mohon\s+cari)\s+(.+?)$", text_lower)
            if match:
                entities["query"] = match.group(1).strip()
        
        elif intent == "calculate":
            match = re.search(r"(?:hitung|kalkulasi|berapa\s+hasil)\s+(.+?)$", text_lower)
            if match:
                entities["expression"] = match.group(1).strip()
            else:
                math_pattern = r'[\d\s+\-*/.()%]+'
                match = re.search(math_pattern, text_lower)
                if match and len(match.group()) > 1:
                    entities["expression"] = match.group().strip()
        
        elif intent == "set_name":
            match = re.search(r"(?:nama\s+saya|panggil\s+aku|namaku|aku\s+|saya\s+)(?:adalah|bernama|dipanggil)?\s*(\w+)", text_lower)
            if match:
                entities["user_name"] = match.group(1).capitalize()
        
        elif intent == "set_reminder":
            match = re.search(r"(?:ingatkan|remind|alarm|pengingat)\s+(.+?)(?:pada\s+(?:jam\s+)?(\d+:\d+)|(\d+)\s+(menit|jam)\s+(lagi)|(nanti|besok|lusa))", text_lower)
            if match:
                entities["reminder_text"] = match.group(1).strip()
                if match.group(2):
                    entities["reminder_time"] = match.group(2)
                elif match.group(3):
                    entities["reminder_time"] = f"{match.group(3)} {match.group(4)} lagi"
        
        elif intent == "add_note":
            match = re.search(r"(?:catat|simpan\s+catatan|buat\s+catatan|note|ingatkan\s+aku|tolong\s+catat)\s+(.+?)$", text_lower)
            if match:
                entities["note_content"] = match.group(1).strip()
        
        elif intent == "translate":
            match = re.search(r"(?:translate|terjemahkan|artikan|ubah\s+ke|terjemah|alih\s+bahasa)\s+(.+?)$", text_lower)
            if match:
                entities["text_to_translate"] = match.group(1).strip()
            lang_match = re.search(r"(?:ke|to|dalam)\s+(indonesia|inggris|english|jepang|korea|prancis|arab|mandarin|cina)", text_lower)
            if lang_match:
                entities["target_lang"] = lang_match.group(1)
        
        elif intent == "currency_convert":
            match = re.search(r"(\d+(?:\.\d+)?)\s*(rp|usd|eur|gbp|idr|myr|sgd|dollar|ringgit|euro)\s*(?:ke|to|=\s*)?\s*(rp|usd|eur|gbp|idr|myr|sgd|dollar|ringgit|euro)", text_lower)
            if match:
                entities["value"] = float(match.group(1))
                entities["from_unit"] = match.group(2)
                entities["to_unit"] = match.group(3)
        
        elif intent == "convert_unit":
            match = re.search(r"(?:konversi|convert)\s+(\d+)\s*(\w+)\s*(?:ke|to)\s*(\w+)", text_lower)
            if match:
                entities["value"] = float(match.group(1))
                entities["from_unit"] = match.group(2)
                entities["to_unit"] = match.group(3)
        
        elif intent == "summarize":
            match = re.search(r"(?:ringkas|summarize|rangkum|kesimpulan|buat\s+ringkasan|ringkasan\s+dari)\s+(.+?)$", text_lower)
            if match:
                entities["text_to_summarize"] = match.group(1).strip()
        
        elif intent == "music_control":
            if any(w in text_lower for w in ["putar", "mainkan", "play", "nyalakan"]):
                entities["command"] = "play"
                match = re.search(r"(?:putar|mainkan|play)\s+(.+?)$", text_lower)
                if match:
                    entities["song"] = match.group(1).strip()
            elif any(w in text_lower for w in ["berhenti", "stop", "pause"]):
                entities["command"] = "stop"
            elif any(w in text_lower for w in ["next", "skip", "berikutnya", "selanjutnya"]):
                entities["command"] = "next"
            elif any(w in text_lower for w in ["volume", "keras", "pelan"]):
                entities["command"] = "volume"
                vol_match = re.search(r"(\d+)", text_lower)
                if vol_match:
                    entities["level"] = int(vol_match.group(1))
        
        elif intent == "pomodoro":
            if any(w in text_lower for w in ["mulai", "start", "set", "aktifkan"]):
                entities["command"] = "start"
            elif any(w in text_lower for w in ["berhenti", "stop", "selesai", "end"]):
                entities["command"] = "stop"
            elif any(w in text_lower for w in ["status", "cek", "sisa"]):
                entities["command"] = "status"
            else:
                entities["command"] = "start"
            dur_match = re.search(r"(\d+)\s*(menit|minute)", text_lower)
            if dur_match:
                entities["duration"] = int(dur_match.group(1))
        
        elif intent == "open_website":
            match = re.search(r"(?:buka\s+website|buka\s+situs|open\s+site)\s+(.+?)$", text_lower)
            if match:
                entities["url"] = match.group(1).strip()
            else:
                match = re.search(r"(?:buka\s+)(https?://\S+|www\.\S+)", text_lower)
                if match:
                    entities["url"] = match.group(1).strip()
        
        elif intent == "search_files":
            match = re.search(r"(?:cari\s+file|search\s+file|temukan\s+file)\s+(.+?)$", text_lower)
            if match:
                entities["file_query"] = match.group(1).strip()
        
        elif intent == "create_file":
            match = re.search(r"(?:buat\s+file|create\s+file|file\s+baru)\s+(.+?)$", text_lower)
            if match:
                entities["file_name"] = match.group(1).strip()
        
        elif intent == "run_command":
            match = re.search(r"(?:jalankan\s+perintah|run\s+command|exec|tolong\s+jalankan|mohon\s+jalankan)\s+(.+?)$", text_lower)
            if match:
                entities["command"] = match.group(1).strip()
        
        elif intent == "search_conversation":
            match = re.search(r"(?:cari\s+percakapan|search\s+conversation|cek\s+riwayat)\s+(.+?)$", text_lower)
            if match:
                entities["search_query"] = match.group(1).strip()
        
        elif intent == "feedback":
            match = re.search(r"(?:rating|penilaian|nilai)\s+(\d+)", text_lower)
            if match:
                entities["rating"] = int(match.group(1))
            else:
                match = re.search(r"(?:feedback|kritik|saran)\s+(.+?)$", text_lower)
                if match:
                    entities["feedback_text"] = match.group(1).strip()
        
        elif intent == "teach":
            match = re.search(r"(?:ajari|ajarkan|belajarlah|learn|teach|ingat\s+ini|catat\s+pengetahuan|simpan\s+ilmu)\s+(.+?)$", text_lower)
            if match:
                entities["knowledge"] = match.group(1).strip()
        
        elif intent == "volume_control":
            vol_match = re.search(r"(\d+)", text_lower)
            if vol_match:
                entities["level"] = int(vol_match.group(1))
            if "mute" in text_lower or "bisukan" in text_lower:
                entities["command"] = "mute"
            elif "naik" in text_lower:
                entities["command"] = "up"
            elif "turun" in text_lower:
                entities["command"] = "down"
            else:
                entities["command"] = "set"
        
        self.last_entities = entities
        return entities
    
    def reset(self):
        """Reset conversation context"""
        self.last_intent = None
        self.last_entities = {}
        self.consecutive_same_intent = 0
