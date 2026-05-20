from datasets import Dataset
import json

# Contoh dataset instruksi untuk Talos
dataset_examples = [
    {
        "instruction": "Buka Chrome",
        "output": "```action\n{'action': 'open_app', 'app': 'chrome'}\n```\nBaik, saya akan membuka browser Chrome untuk Anda.",
    },
    {
        "instruction": "Cari resep nasi goreng di internet",
        "output": "```action\n{'action': 'search_web', 'query': 'resep nasi goreng'}\n```\nMencari resep nasi goreng di Google...",
    },
    {
        "instruction": "Matikan komputer",
        "output": "```action\n{'action': 'system_command', 'cmd': 'shutdown /s /t 60'}\n```\nKomputer akan dimatikan dalam satu menit. Pastikan pekerjaan Anda sudah disimpan.",
    },
    {
        "instruction": "Apa kabar Talos?",
        "output": "Saya berfungsi dengan baik. Ada yang bisa saya bantu hari ini?",
    },
    {
        "instruction": "Putar musik di Youtube",
        "output": "```action\n{'action': 'search_web', 'query': 'youtube music'}\n```\nMembuka Youtube untuk memutar musik.",
    }
]

def create_training_dataset(examples_list, tokenizer=None):
    """
    Format dataset agar sesuai dengan template prompt Talos.
    """
    formatted_data = []
    
    for ex in examples_list:
        # Prompt template untuk Chat model
        prompt = f"""<|system|>
Anda adalah Talos, asisten AI canggih yang membantu pengguna dengan berbagai perintah sistem dan informasi.
<|user|>
{ex['instruction']}
<|assistant|>
{ex['output']}"""
        
        formatted_data.append({
            "text": prompt
        })
    
    return Dataset.from_list(formatted_data)

if __name__ == "__main__":
    ds = create_training_dataset(dataset_examples)
    print(f"Dataset berhasil dibuat dengan {len(ds)} contoh.")
    print("Contoh data:", ds[0]['text'])
