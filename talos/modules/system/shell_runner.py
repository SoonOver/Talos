"""
Shell Runner (Sandboxed)
========================
Menjalankan perintah shell dengan keamanan dasar.
Hanya perintah yang di-whitelist yang bisa dijalankan.
"""

import subprocess
import logging
import shlex
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

# Daftar perintah yang diizinkan
WHITELISTED_COMMANDS = [
    "dir", "ls", "pwd", "echo", "whoami", "hostname",
    "ipconfig", "ifconfig", "netstat", "ping", "tracert",
    "systeminfo", "tasklist", "ps",
    "date", "time", "cal",
    "cat", "type", "head", "tail",
    "find", "grep",
]


def is_command_safe(command: str) -> Tuple[bool, str]:
    """Cek apakah perintah aman untuk dijalankan"""
    try:
        parts = shlex.split(command)
    except ValueError:
        return False, "Perintah tidak valid"
    
    if not parts:
        return False, "Perintah kosong"
    
    base_cmd = parts[0].lower()
    
    # Cek whitelist
    if base_cmd in WHITELISTED_COMMANDS:
        return True, ""
    
    # Cek command berbahaya
    dangerous = ["rm", "del", "format", "dd", "mkfs", "shutdown", "reboot",
                  "init", "poweroff", "halt", ">", "|", "&&", "||"]
    
    for d in dangerous:
        if d in command.lower():
            return False, f"Perintah '{d}' tidak diizinkan untuk alasan keamanan"
    
    return False, f"Perintah '{base_cmd}' tidak ada dalam daftar izin"


def run_command(command: str, timeout: int = 10) -> Tuple[bool, str]:
    """Jalankan perintah shell dengan sandbox"""
    safe, reason = is_command_safe(command)
    if not safe:
        return False, f"❌ {reason}"
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        if result.returncode == 0:
            output = result.stdout.strip()
            return True, output if output else "✅ Perintah berhasil dijalankan"
        else:
            error = result.stderr.strip()
            return False, f"❌ Error: {error}"
    
    except subprocess.TimeoutExpired:
        return False, f"⏱️ Perintah timeout setelah {timeout} detik"
    except Exception as e:
        return False, f"❌ Error: {str(e)}"
