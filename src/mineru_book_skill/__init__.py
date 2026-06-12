"""mineru-book-skill: Turn PDFs into structured knowledge bases using MinerU."""

__version__ = "0.1.0"
__all__ = ["build", "query", "list_books", "load_structured_doc"]

from .build import build
from .query import query
from .kb_storage import load_structured_doc, list_books