"""
Talos AI Assistant v3.0
=======================
Entry point utama dengan arsitektur modular 6-layer.
"""

import os
import sys
import logging
from typing import Optional

# Setup logging
from talos.config.settings import Settings
logging.basicConfig(level=getattr(logging, Settings.LOG_LEVEL), format=Settings.LOG_FORMAT)
logger = logging.getLogger(__name__)


def run_cli():
    """Jalankan Talos dalam mode CLI"""
    from talos.input.cli import CLIInput
    from talos.output.rich_renderer import RichRenderer
    from talos.core.llm_engine import LLMEngine
    from talos.core.intent_router import IntentRouter
    from talos.core.persona import Persona
    from talos.memory.short_term import ShortTermMemory
    from talos.memory.long_term import LongTermMemory
    
    # Inisialisasi komponen
    renderer = RichRenderer()
    cli = CLIInput()
    short_mem = ShortTermMemory(max_messages=Settings.SHORT_TERM_MAX)
    long_mem = LongTermMemory(db_path=Settings.DB_PATH)
    persona = Persona()
    router = IntentRouter()
    
    # Cek model
    if not os.path.exists(Settings.MODEL_PATH):
        renderer.print_warning(f"Model tidak ditemukan di: {Settings.MODEL_PATH}")
        renderer.print_info("Jalankan dengan: python main.py --server (mode dashboard)")
        return
    
    # Inisialisasi LLM
    renderer.print_info("Memuat model AI...")
    engine = LLMEngine(
        model_path=Settings.MODEL_PATH,
        n_ctx=Settings.LLM_N_CTX,
        n_threads=Settings.LLM_N_THREADS,
        max_tokens=Settings.LLM_MAX_TOKENS,
        temperature=Settings.LLM_TEMPERATURE,
        top_p=Settings.LLM_TOP_P,
    )
    
    if not engine.is_loaded():
        renderer.print_error("Gagal memuat model!")
        return
    
    renderer.print_success(f"Model siap! ({os.path.basename(Settings.MODEL_PATH)})")
    renderer.print_divider()
    
    # Main loop
    renderer.print_info("Talos siap! Ketik 'exit' untuk keluar, 'help' untuk bantuan.")
    
    while True:
        try:
            user_input = cli.get_input()
            if user_input is None:
                break
            
            if user_input.lower() in ["exit", "quit", "keluar"]:
                renderer.print_info("Sampai jumpa!")
                break
            
            if user_input.lower() in ["help", "bantuan", "?"]:
                _show_help(renderer)
                continue
            
            if user_input.lower() == "stats":
                _show_stats(renderer, short_mem, long_mem)
                continue
            
            # Simpan ke short-term memory
            short_mem.add("user", user_input)
            
            # Dapatkan konteks
            context = short_mem.get_context(limit=Settings.CONTEXT_LIMIT)
            
            # Deteksi intent
            intent = router.classify(user_input)
            
            # Format prompt dengan konteks dan persona
            formatted_prompt = persona.format_prompt(user_input, context)
            
            # Generate respons
            response = engine.generate(formatted_prompt)
            
            # Simpan respons
            short_mem.add("assistant", response)
            long_mem.save_conversation("default", "user", user_input, intent)
            long_mem.save_conversation("default", "assistant", response)
            
            # Tampilkan respons
            renderer.print_divider()
            renderer.print(response)
            renderer.print_divider()
            
        except KeyboardInterrupt:
            renderer.print_info("\nSampai jumpa!")
            break
        except Exception as e:
            logger.error(f"Error: {e}", exc_info=True)
            renderer.print_error(f"Terjadi error: {e}")


def run_server():
    """Jalankan Talos dalam mode Web Server"""
    from talos.output.rich_renderer import RichRenderer
    
    renderer = RichRenderer()
    renderer.print_info("Memulai Talos Web Server...")
    
    port = Settings.SERVER_PORT
    
    try:
        import uvicorn
        import webbrowser
        import threading
        import time
        
        # Buka browser otomatis
        def open_browser():
            time.sleep(2)
            webbrowser.open(f"http://127.0.0.1:{port}")
        
        threading.Thread(target=open_browser, daemon=True).start()
        
        from server import app
        renderer.print_success(f"Server berjalan di http://127.0.0.1:{port}")
        uvicorn.run(app, host=Settings.SERVER_HOST, port=port, log_level="warning")
        
    except ImportError:
        renderer.print_error("uvicorn tidak terinstall. Install dengan: pip install uvicorn")
    except KeyboardInterrupt:
        renderer.print_info("\nServer dimatikan.")


def _show_help(renderer):
    """Tampilkan bantuan"""
    from talos.output.rich_renderer import RichRenderer
    
    help_text = """
    Perintah yang tersedia:
    - help, ?, bantuan : Tampilkan bantuan ini
    - exit, quit, keluar : Keluar dari Talos
    - stats : Tampilkan statistik memori
    
    Fitur:
    - Tanya jawab umum dengan AI
    - Memori percakapan (short-term & long-term)
    - Deteksi intent otomatis
    - Output dengan formatting Rich
    """
    renderer.print_panel(help_text.strip(), title="📖 Bantuan Talos")


def _show_stats(renderer, short_mem, long_mem):
    """Tampilkan statistik"""
    stats = long_mem.get_stats()
    rows = [
        ["Short-term Memory", str(short_mem.count()), f"{short_mem.max_messages} max"],
        ["Facts", str(stats.get("facts", 0)), "Pengetahuan"],
        ["Preferences", str(stats.get("preferences", 0)), "Preferensi"],
        ["Conversations", str(stats.get("conversation_history", 0)), "Riwayat"],
        ["Notes", str(stats.get("notes", 0)), "Catatan"],
    ]
    renderer.print_table("📊 Statistik Talos", ["Komponen", "Jumlah", "Keterangan"], rows)


def main():
    """Entry point utama"""
    args = sys.argv[1:]
    
    if "--server" in args or "-s" in args:
        run_server()
    elif "--help" in args or "-h" in args:
        print("""
Talos AI Assistant v3.0
Penggunaan:
  python main.py           : Mode CLI (default)
  python main.py --server  : Mode Web Server
  python main.py --help    : Tampilkan bantuan ini
        """)
    else:
        run_cli()


if __name__ == "__main__":
    main()
