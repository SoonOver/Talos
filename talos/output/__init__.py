"""
Output Layer - Layer 6
======================
Output ke berbagai media: terminal (Rich), suara (TTS), web.
"""

from talos.output.rich_renderer import RichRenderer
from talos.output.tts import TTSOutput
from talos.output.web_ui import WebUI

__all__ = ["RichRenderer", "TTSOutput", "WebUI"]
