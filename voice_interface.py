import speech_recognition as sr
import pyttsx3
import threading
import time

class VoiceInterface:
    def __init__(self):
        # Inisialisasi TTS
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 170)  # Kecepatan bicara
        self.tts_engine.setProperty('volume', 1.0)
        
        # Pilih suara (biasanya indeks 0 adalah pria, 1 wanita)
        voices = self.tts_engine.getProperty('voices')
        if len(voices) > 0:
            self.tts_engine.setProperty('voice', voices[0].id)

        # Inisialisasi STT
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Optimasi noise
        with self.microphone as source:
            print("[*] Menyesuaikan noise lingkungan...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

    def speak(self, text):
        """
        Mengubah teks menjadi suara secara sinkron.
        """
        if not text:
            return
            
        print(f"[Talos]: {text}")
        self.tts_engine.say(text)
        self.tts_engine.runAndWait()

    def listen(self, prompt_message="Mendengarkan..."):
        """
        Mendengarkan input suara dari pengguna.
        """
        with self.microphone as source:
            print(f"[*] {prompt_message}")
            try:
                # Timeout 5 detik untuk mulai bicara, limit 10 detik bicara
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                print("[*] Memproses suara...")
                
                # Menggunakan Google Speech Recognition (butuh internet)
                # Untuk offline, bisa gunakan Whisper atau Sphinx (lebih berat)
                text = self.recognizer.recognize_google(audio, language="id-ID")
                print(f"[User]: {text}")
                return text
            except sr.WaitTimeoutError:
                return None
            except sr.UnknownValueError:
                print("[-] Suara tidak jelas.")
                return None
            except Exception as e:
                print(f"[-] Error STT: {e}")
                return None

    def listen_for_wake_word(self, wake_word="talos"):
        """
        Fungsi sederhana untuk mendengarkan wake word.
        """
        while True:
            text = self.listen("Katakan 'Talos' untuk memulai...")
            if text and wake_word.lower() in text.lower():
                return True
            time.sleep(0.5)
