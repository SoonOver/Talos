"""
Weather Information
===================
Mendapatkan informasi cuaca dari wttr.in.
"""

import json
import logging
import urllib.request
from typing import Optional, Dict

logger = logging.getLogger(__name__)


def get_weather(city: str = "") -> Optional[str]:
    """Dapatkan informasi cuaca"""
    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=%C+%t+%h+%w&lang=id"
        if not city:
            url = "https://wttr.in/?format=%C+%t+%h+%w&lang=id"
        
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.read().decode().strip()
    except Exception as e:
        logger.error(f"Weather error: {e}")
        return None


def get_weather_forecast(city: str = "") -> Optional[str]:
    """Dapatkan prakiraan cuaca"""
    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=4&lang=id"
        if not city:
            url = "https://wttr.in/?format=4&lang=id"
        
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.read().decode().strip()
    except Exception as e:
        logger.error(f"Weather forecast error: {e}")
        return None
