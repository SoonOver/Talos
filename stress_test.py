import sys
import os
import json
import io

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

def run_stress_test():
    engine = EnhancedTalosEngine()
    
    test_cases = [
        # 1. System Monitoring
        "Talos, cek penggunaan CPU dan RAM sekarang",
        "Bagaimana kondisi baterai laptop saya?",
        "Status sistem secara keseluruhan",
        
        # 2. Tools & Utilities
        "Hitung hasil dari (250 * 4) / 5 + 150",
        "Buatkan password kuat sepanjang 20 karakter dengan simbol",
        "Cari tahu apa berita terbaru hari ini di Indonesia",
        "Berikan saya fakta menarik tentang luar angkasa",
        
        # 3. Web & Apps
        "Buka browser Chrome dan cari tutorial python",
        "Tolong buka website youtube.com",
        "Jalankan aplikasi notepad",
        
        # 4. Location Intelligence (The tricky part)
        "Tunjukkan lokasi Jakarta di peta",
        "Pindah ke Los Angeles",
        "Bagaimana cuaca di Tokyo saat ini?",
        "Ceritakan tentang Bali",
        
        # 5. Music Control (The fixed part)
        "Putar lagu Linkin Park Numb",
        "Mainkan musik dari Queen - Bohemian Rhapsody",
        "Download lagu Alan Walker Faded",
        "Berhenti musik",
        
        # 6. Intent Overlap & Complex Phrases
        "Talos, tolong buka kalkulator lalu hitung 500 dibagi 2",
        "Cari data tentang kota London di internet",
        "Berapa jam sekarang di Jakarta?",
        
        # 7. Fallback / Reasoning
        "Siapa namamu?",
        "Apa yang bisa kamu lakukan untuk membantu saya hari ini?",
        "Jelaskan prinsip kerja sistem operasi secara singkat"
    ]
    
    print("="*60)
    print(" TALOS COMMAND CENTER - STRESS TEST SESSION")
    print("="*60)
    
    results = []
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n[{i}] USER: {test}")
        try:
            # Simulate processing
            res = engine.process_input(test, "Tester")
            intent = res.get('intent', 'unknown')
            response = res.get('response', 'NO_RESPONSE')
            
            # Clean up response for display
            clean_resp = response.replace('\n', ' ')[:100] + "..." if len(response) > 100 else response
            
            print(f"    INTENT: {intent}")
            print(f"    TALOS : {clean_resp}")
            
            results.append({
                "query": test,
                "intent": intent,
                "success": intent != "unknown"
            })
        except Exception as e:
            print(f"    ERROR : {str(e)}")
            results.append({
                "query": test,
                "error": str(e),
                "success": False
            })
            
    print("\n" + "="*60)
    success_count = sum(1 for r in results if r.get('success'))
    print(f" TEST SUMMARY: {success_count}/{len(test_cases)} Successful")
    print("="*60)

if __name__ == "__main__":
    run_stress_test()
