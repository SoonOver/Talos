try:
    import os

    print("Mencoba import EnhancedTalosEngine...")
    from enhanced_engine import EnhancedTalosEngine
    print("Import berhasil. Mencoba inisialisasi...")
    os.environ.setdefault("TALOS_MODEL_PATH", "__missing_model_for_smoke_test__.gguf")
    engine = EnhancedTalosEngine()
    print("Inisialisasi berhasil.")
except Exception as e:
    print(f"Gagal: {e}")
