"""
Rich Terminal Output - Layer 6
==============================
Output yang kaya dengan formatting menggunakan Rich library.
"""

import logging
from typing import Optional, Dict, List

logger = logging.getLogger(__name__)


class RichRenderer:
    """
    Terminal output dengan formatting Rich.
    Menyediakan output yang lebih menarik dan terstruktur.
    """
    
    def __init__(self):
        self.console = None
        self._init_rich()
    
    def _init_rich(self):
        """Inisialisasi Rich console"""
        try:
            from rich.console import Console
            from rich.table import Table
            from rich.panel import Panel
            from rich.markdown import Markdown
            from rich.syntax import Syntax
            from rich.progress import Progress
            from rich import box
            
            self.console = Console()
            self.Table = Table
            self.Panel = Panel
            self.Markdown = Markdown
            self.Syntax = Syntax
            self.Progress = Progress
            self.box = box
            logger.info("Rich renderer initialized")
        except ImportError:
            logger.warning("Rich tidak terinstall. Output akan plain text.")
    
    def print(self, text: str, style: str = ""):
        """Print teks dengan style"""
        if self.console:
            self.console.print(text, style=style)
        else:
            print(text)
    
    def print_info(self, text: str):
        """Print info message"""
        if self.console:
            self.console.print(f"ℹ️ {text}", style="cyan")
        else:
            print(f"[INFO] {text}")
    
    def print_success(self, text: str):
        """Print success message"""
        if self.console:
            self.console.print(f"✅ {text}", style="green")
        else:
            print(f"[OK] {text}")
    
    def print_error(self, text: str):
        """Print error message"""
        if self.console:
            self.console.print(f"❌ {text}", style="bold red")
        else:
            print(f"[ERROR] {text}")
    
    def print_warning(self, text: str):
        """Print warning message"""
        if self.console:
            self.console.print(f"⚠️ {text}", style="yellow")
        else:
            print(f"[WARN] {text}")
    
    def print_table(self, title: str, columns: List[str], rows: List[List]):
        """Print data dalam format tabel"""
        if self.console:
            table = self.Table(title=title, box=self.box.ROUNDED)
            for col in columns:
                table.add_column(col, style="cyan")
            for row in rows:
                table.add_row(*[str(cell) for cell in row])
            self.console.print(table)
        else:
            print(f"\n=== {title} ===")
            print(" | ".join(columns))
            print("-" * 50)
            for row in rows:
                print(" | ".join(str(cell) for cell in row))
    
    def print_panel(self, text: str, title: str = ""):
        """Print teks dalam panel"""
        if self.console:
            panel = self.Panel(text, title=title, border_style="blue")
            self.console.print(panel)
        else:
            if title:
                print(f"\n--- {title} ---")
            print(text)
    
    def print_markdown(self, text: str):
        """Print teks markdown"""
        if self.console:
            md = self.Markdown(text)
            self.console.print(md)
        else:
            print(text)
    
    def print_code(self, code: str, language: str = "python"):
        """Print code dengan syntax highlighting"""
        if self.console:
            syntax = self.Syntax(code, language, theme="monokai")
            self.console.print(syntax)
        else:
            print(code)
    
    def print_divider(self, char: str = "─", length: int = 50):
        """Print garis pemisah"""
        line = char * length
        if self.console:
            self.console.print(line, style="dim")
        else:
            print(line)
