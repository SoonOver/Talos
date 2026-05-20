"""
Input Layer - Layer 1
=====================
Menerima input dari berbagai sumber: CLI, Voice, File.
"""

from talos.input.cli import CLIInput
from talos.input.voice_stt import VoiceSTT
from talos.input.file_reader import FileReader

__all__ = ["CLIInput", "VoiceSTT", "FileReader"]
