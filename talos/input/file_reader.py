"""
File Reader Input - Layer 1
===========================
Membaca berbagai format file (PDF, TXT, DOCX) untuk input ke Talos.
Fase 3 - membutuhkan library tambahan.
"""

import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class FileReader:
    """
    File reader untuk berbagai format.
    Mendukung TXT, PDF, dan DOCX.
    """
    
    def __init__(self):
        self.supported_formats = {
            ".txt": self._read_txt,
            ".md": self._read_txt,
            ".py": self._read_txt,
            ".json": self._read_txt,
            ".yaml": self._read_txt,
            ".yml": self._read_txt,
            ".csv": self._read_txt,
            ".xml": self._read_txt,
            ".html": self._read_txt,
            ".css": self._read_txt,
            ".js": self._read_txt,
        }
    
    def read(self, file_path: str) -> Optional[str]:
        """Baca file berdasarkan ekstensi"""
        if not os.path.exists(file_path):
            logger.error(f"File tidak ditemukan: {file_path}")
            return None
        
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in self.supported_formats:
            return self.supported_formats[ext](file_path)
        else:
            # Coba library tambahan
            if ext == ".pdf":
                return self._read_pdf(file_path)
            elif ext == ".docx":
                return self._read_docx(file_path)
            else:
                logger.warning(f"Format tidak didukung: {ext}")
                return None
    
    def _read_txt(self, file_path: str) -> Optional[str]:
        """Baca file teks"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                logger.error(f"Error membaca {file_path}: {e}")
                return None
    
    def _read_pdf(self, file_path: str) -> Optional[str]:
        """Baca file PDF"""
        try:
            import PyPDF2
            text = []
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text.append(page.extract_text())
            return "\n".join(text)
        except ImportError:
            logger.warning("PyPDF2 tidak terinstall. Install dengan: pip install PyPDF2")
            return None
        except Exception as e:
            logger.error(f"Error membaca PDF {file_path}: {e}")
            return None
    
    def _read_docx(self, file_path: str) -> Optional[str]:
        """Baca file DOCX"""
        try:
            import docx
            doc = docx.Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs])
        except ImportError:
            logger.warning("python-docx tidak terinstall. Install dengan: pip install python-docx")
            return None
        except Exception as e:
            logger.error(f"Error membaca DOCX {file_path}: {e}")
            return None
