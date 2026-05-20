import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model

# Opsi model ringan untuk PC spek rendah (CPU focus)
MODEL_OPTIONS = {
    "tinyllama": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",  # ~1.1B params, sangat ringan
    "phi-2": "microsoft/phi-2",                         # ~2.7B params, cerdas tapi sedikit lebih berat
    "qwen": "Qwen/Qwen-1_8B-Chat",                      # ~1.8B params, bagus untuk multilingual
}

def load_base_model(model_name="tinyllama"):
    """
    Memuat model dasar dengan optimasi untuk penggunaan CPU.
    """
    model_id = MODEL_OPTIONS.get(model_name, MODEL_OPTIONS["tinyllama"])
    
    print(f"[*] Memuat tokenizer untuk {model_id}...")
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    
    # Pastikan pad_token ada
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    print(f"[*] Memuat model {model_id} ke CPU...")
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float32,  # Gunakan float32 untuk CPU
        low_cpu_mem_usage=True,
        device_map="cpu"
    )
    
    return model, tokenizer

def setup_lora_model(base_model):
    """
    Konfigurasi LoRA (Low-Rank Adaptation) agar training hemat RAM.
    """
    lora_config = LoraConfig(
        r=8, 
        lora_alpha=16,
        target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )
    
    model = get_peft_model(base_model, lora_config)
    model.print_trainable_parameters()
    return model
