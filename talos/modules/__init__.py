"""
Modules Layer - Layer 5
=======================
Modul-modul skill untuk Talos: system, web, cybersec, productivity.
"""

from talos.modules.system import process_monitor, network_info, shell_runner
from talos.modules.web import wiki_search, weather

__all__ = ["process_monitor", "network_info", "shell_runner", "wiki_search", "weather"]
