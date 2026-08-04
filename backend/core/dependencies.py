"""FastAPI 依赖注入"""

from services.pdf_parser import PDFParser
from services.chunker import TextChunker
from services.vector_store import vector_store


def get_pdf_parser() -> PDFParser:
    return PDFParser()


def get_chunker() -> TextChunker:
    from config import settings
    return TextChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )


def get_vector_store():
    return vector_store
