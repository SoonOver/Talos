"""
Network Information
===================
Mendapatkan informasi jaringan menggunakan psutil dan socket.
"""

import psutil
import socket
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


def get_network_info() -> Dict:
    """Dapatkan informasi jaringan"""
    addrs = psutil.net_if_addrs()
    stats = psutil.net_if_stats()
    
    interfaces = {}
    for name, addr_list in addrs.items():
        interface_info = {"addresses": [], "speed": None, "isup": False}
        
        if name in stats:
            interface_info["speed"] = stats[name].speed
            interface_info["isup"] = stats[name].isup
        
        for addr in addr_list:
            interface_info["addresses"].append({
                "family": str(addr.family),
                "address": addr.address,
                "netmask": addr.netmask,
            })
        
        interfaces[name] = interface_info
    
    return {
        "interfaces": interfaces,
        "hostname": socket.gethostname(),
    }


def get_public_ip() -> str:
    """Dapatkan IP publik (via API)"""
    try:
        import urllib.request
        with urllib.request.urlopen("https://api.ipify.org", timeout=5) as response:
            return response.read().decode().strip()
    except Exception as e:
        logger.error(f"Gagal mendapatkan IP publik: {e}")
        return "Tidak dapat dijangkau"


def get_local_ip() -> str:
    """Dapatkan IP lokal"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"
