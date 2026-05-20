import sys
import os
import json
import io
import time
import datetime

# Fix encoding for Windows terminal
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Ensure we can import from current directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from enhanced_engine import EnhancedTalosEngine
except ImportError:
    print("Error: Could not import EnhancedTalosEngine.")
    sys.exit(1)

def run_ultra_stress_test():
    print("[*] Initializing Talos Enhanced Engine for Ultra Stress Test...")
    engine = EnhancedTalosEngine()
    
    # Definisi kategori tes
    test_categories = {
        "Sistem & Monitoring": [
            "Cek CPU, RAM, dan sisa baterai sekaligus",
            "Tampilkan status kesehatan sistem saya",
            "Informasi hardware lengkap PC ini",
            "Cek penggunaan disk di drive C",
            "Monitor performa sistem sekarang"
        ],
        "Utilitas & Kalkulasi": [
            "Hitung 500 * (12 + 8) / 2 + 100",
            "Berapa akar kuadrat dari 144 dikali 5?",
            "Buatkan 5 password acak yang berbeda panjang 16 karakter",
            "Generate UUID versi 4",
            "Konversi 1 BTC ke USD",
            "Berapa hasil sin(90) ditambah cos(0)?"
        ],
        "Web, Navigasi & Media": [
            "Buka chrome lalu cari tentang kecerdasan buatan",
            "Kunjungi situs https://github.com/trending",
            "Buka youtube dan cari lagu lofi hip hop",
            "Mainkan playlist musik rock favorit",
            "Cari berita terbaru tentang teknologi di Indonesia",
            "Download musik Alan Walker - Spectre",
            "Pindahkan peta ke koordinat 40.7128, -74.0060",
            "Cari lokasi menara Eiffel di peta"
        ],
        "Konteks & Memori (Multi-turn)": [
            ["Halo Talos, nama saya Osmium", "Siapa nama saya?", "Apa kamu ingat hobi saya?", "Tolong catat kalau saya suka main game"],
            ["Buka aplikasi Notepad", "Lalu tulis 'Hello World' di sana", "Simpan filenya dengan nama test.txt"],
            ["Cari cuaca di Jakarta", "Lalu bagaimana dengan di Bandung?", "Suhu di sana lebih dingin tidak?"],
            ["Set reminder buat jam 7 malam", "Remindernya tentang apa?", "Makan malam bersama keluarga"]
        ],
        "Perintah Kompleks (Compound)": [
            "Tolong buka notepad, kalkulator, dan chrome bersamaan",
            "Cari berita hari ini lalu buatkan ringkasannya",
            "Ambil screenshot lalu simpan di desktop",
            "Cek baterai dan jika di bawah 20% tolong peringatkan saya",
            "Hitung 100 + 200 lalu buka hasil hitungannya di google"
        ],
        "Bahasa & Sentimen": [
            "Saya sangat senang hari ini karena project saya berhasil!",
            "Aduh, PC saya lambat banget, saya kesal sekali!",
            "Terima kasih banyak ya Talos, kamu sangat membantu.",
            "Gila, ini keren banget kemampuannya!",
            "Tolong terjemahkan kalimat 'I love programming' ke Bahasa Jepang dan Korea",
            "Artikan 'Artificial Intelligence' ke Bahasa Indonesia"
        ],
        "Teknis & Programming": [
            "Buatkan cuplikan kode Python untuk sorting list",
            "Jelaskan apa itu Docker dan containerization",
            "Bagaimana cara membuat REST API dengan FastAPI?",
            "Apa itu algoritma Dijkstra?",
            "Tunjukkan cara query SQL untuk join dua tabel"
        ],
        "Edge Cases & Karakter Aneh": [
            "",
            "        ",
            "!@#$%^&*()_+",
            "1234567890",
            "<html><body><h1>Test</h1></body></html>",
            "SELECT * FROM users WHERE id = 1; --",
            '{"action": "shutdown"}',
            "Can you speak English? Please introduce yourself."
        ]
    }
    
    print("="*80, flush=True)
    print(" " * 20 + "TALOS ULTRA STRESS TEST REPORT", flush=True)
    print("="*80, flush=True)
    print(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
    print(f"Engine Version: 3.0 Enhanced", flush=True)
    print("="*80, flush=True)
    
    total_tests = 0
    total_success = 0
    category_reports = []
    
    for category, queries in test_categories.items():
        print(f"\n>>> CATEGORY: {category}", flush=True)
        cat_success = 0
        cat_total = 0
        
        for q_set in queries:
            if isinstance(q_set, list):
                # Handle multi-turn
                print(f"    [Multi-turn Session]", flush=True)
                for sub_q in q_set:
                    cat_total += 1
                    total_tests += 1
                    print(f"      Q: {sub_q}", flush=True)
                    try:
                        res = engine.process_input(sub_q, "Admin")
                        intent = res.get('intent', 'unknown')
                        print(f"      A: [{intent}] {res.get('response', '')[:80]}...", flush=True)
                        if intent != "unknown":
                            cat_success += 1
                            total_success += 1
                    except Exception as e:
                        print(f"      ERR: {str(e)}", flush=True)
            else:
                # Single turn
                cat_total += 1
                total_tests += 1
                print(f"    Q: {q_set}", flush=True)
                try:
                    res = engine.process_input(q_set, "Admin")
                    intent = res.get('intent', 'unknown')
                    print(f"    A: [{intent}] {res.get('response', '')[:80]}...", flush=True)
                    if intent != "unknown":
                        cat_success += 1
                        total_success += 1
                except Exception as e:
                    print(f"    ERR: {str(e)}", flush=True)
        
        category_reports.append((category, cat_success, cat_total))
    
    # Final Report Generation
    print("\n\n" + "="*80, flush=True)
    print(" " * 30 + "FINAL SUMMARY", flush=True)
    print("="*80, flush=True)
    
    for cat, succ, tot in category_reports:
        percentage = (succ/tot)*100 if tot > 0 else 0
        bar = "█" * int(percentage/5) + "░" * (20 - int(percentage/5))
        print(f"{cat:<30} | {bar} | {succ}/{tot} ({percentage:.1f}%)", flush=True)
        
    overall_percentage = (total_success/total_tests)*100 if total_tests > 0 else 0
    print("-" * 80, flush=True)
    print(f"TOTAL PERFORMANCE              | {total_success}/{total_tests} ({overall_percentage:.1f}%)", flush=True)
    print("="*80, flush=True)
    
    # Recommendation based on results
    print("\nOBSERVATIONS:", flush=True)
    if overall_percentage > 90:
        print("[-] System is extremely stable and intent detection is accurate.", flush=True)
    elif overall_percentage > 70:
        print("[-] System is stable but needs refinement in complex/edge cases.")
    else:
        print("[-] Significant intent detection gaps found. Review pattern matching logic.")

if __name__ == "__main__":
    run_ultra_stress_test()
