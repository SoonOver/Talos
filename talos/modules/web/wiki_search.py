"""
Wikipedia Search
================
Mencari informasi dari Wikipedia API.
"""

import json
import logging
import urllib.request
import urllib.parse
from typing import Optional, Dict

logger = logging.getLogger(__name__)

WIKIPEDIA_API = "https://id.wikipedia.org/w/api.php"


def search_wikipedia(query: str, lang: str = "id") -> Optional[Dict]:
    """Cari di Wikipedia"""
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": query,
        "srlimit": 3,
        "utf8": 1,
    }
    
    api_url = f"https://{lang}.wikipedia.org/w/api.php"
    url = f"{api_url}?{urllib.parse.urlencode(params)}"
    
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode())
            
            if "query" in data and "search" in data["query"]:
                results = data["query"]["search"]
                if results:
                    return {
                        "title": results[0]["title"],
                        "snippet": results[0]["snippet"].replace("<span class=\"searchmatch\">", "").replace("</span>", ""),
                        "url": f"https://{lang}.wikipedia.org/wiki/{urllib.parse.quote(results[0]['title'])}",
                    }
        return None
    except Exception as e:
        logger.error(f"Wikipedia search error: {e}")
        return None


def get_wikipedia_summary(title: str, lang: str = "id") -> Optional[str]:
    """Dapatkan ringkasan artikel Wikipedia"""
    params = {
        "action": "query",
        "format": "json",
        "prop": "extracts",
        "exintro": True,
        "explaintext": True,
        "titles": title,
        "utf8": 1,
    }
    
    api_url = f"https://{lang}.wikipedia.org/w/api.php"
    url = f"{api_url}?{urllib.parse.urlencode(params)}"
    
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode())
            
            pages = data.get("query", {}).get("pages", {})
            for page_id, page in pages.items():
                if page_id != "-1" and "extract" in page:
                    return page["extract"][:500]
        return None
    except Exception as e:
        logger.error(f"Wikipedia summary error: {e}")
        return None
