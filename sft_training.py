from transformers import TrainingArguments
from trl import SFTTrainer
from model_setup import load_base_model, setup_lora_model
from dataset_prep import create_training_dataset, dataset_examples
import torch

def train_talos():
    print("[*] Memulai persiapan training Talos...")
    
    # 1. Load Model & Tokenizer
    model, tokenizer = load_base_model("tinyllama")
    
    # 2. Setup LoRA
    model = setup_lora_model(model)
    
    # 3. Persiapkan Dataset
    train_dataset = create_training_dataset(dataset_examples)
    
    # 4. Konfigurasi Training (Dioptimalkan untuk CPU & RAM terbatas)
    training_args = TrainingArguments(
        output_dir="./talos-model",
        num_train_epochs=5,
        per_device_train_batch_size=1,      # RAM terbatas
        gradient_accumulation_steps=4,      # Simulasi batch size lebih besar
        learning_rate=2e-4,
        weight_decay=0.01,
        logging_steps=5,
        save_strategy="epoch",
        fp16=False,                         # CPU tidak mendukung fp16 dengan baik
        push_to_hub=False,
        report_to="none"
    )
    
    # 5. Inisialisasi Trainer
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        dataset_text_field="text",
        max_seq_length=512,
        tokenizer=tokenizer,
    )
    
    print("[*] Memulai proses training...")
    trainer.train()
    
    # 6. Simpan Model Hasil Fine-tuning
    print("[*] Menyimpan model ke ./talos-final")
    trainer.save_model("./talos-final")
    tokenizer.save_pretrained("./talos-final")
    print("[+] Training selesai!")

if __name__ == "__main__":
    train_talos()
