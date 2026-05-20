"""
System Process Monitor
======================
Memantau proses sistem menggunakan psutil.
"""

import psutil
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


def get_process_list(sort_by: str = "cpu") -> List[Dict]:
    """Dapatkan daftar proses"""
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
        try:
            processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    
    if sort_by == "cpu":
        processes.sort(key=lambda x: x.get('cpu_percent', 0) or 0, reverse=True)
    elif sort_by == "memory":
        processes.sort(key=lambda x: x.get('memory_percent', 0) or 0, reverse=True)
    
    return processes[:20]


def get_system_resources() -> Dict:
    """Dapatkan resource sistem"""
    cpu_percent = psutil.cpu_percent(interval=0.5)
    cpu_count = psutil.cpu_count()
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "cpu_percent": cpu_percent,
        "cpu_count": cpu_count,
        "memory_total": memory.total / (1024**3),
        "memory_used": memory.used / (1024**3),
        "memory_percent": memory.percent,
        "disk_total": disk.total / (1024**3),
        "disk_used": disk.used / (1024**3),
        "disk_percent": disk.percent,
    }


def kill_process(pid: int) -> bool:
    """Mematikan proses berdasarkan PID"""
    try:
        proc = psutil.Process(pid)
        proc.terminate()
        return True
    except Exception as e:
        logger.error(f"Gagal mematikan proses {pid}: {e}")
        return False
