"""PDF 解析服务 —— 使用 PyMuPDF 提取文本、页码和元数据"""

from pathlib import Path
from typing import List

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.documents import Document
from loguru import logger


class PDFParser:
    """PDF 文档解析器

    封装 PyMuPDFLoader，逐页提取文本并保留页码和文档来源信息，
    为后续引用溯源提供基础。
    """

    def parse(self, file_path: str | Path) -> List[Document]:
        """解析 PDF 文件

        Args:
            file_path: PDF 文件路径

        Returns:
            List[Document]: 每页一个 Document，metadata 包含 page、source、title、author
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"PDF 文件不存在: {file_path}")

        if file_path.suffix.lower() != ".pdf":
            raise ValueError(f"不支持的文件类型: {file_path.suffix}，仅支持 PDF")

        logger.info(f"开始解析 PDF: {file_path.name}")

        loader = PyMuPDFLoader(str(file_path))
        documents = loader.load()

        # 从 PDF 元数据中提取标题和作者
        import fitz  # pymupdf

        doc = fitz.open(str(file_path))
        metadata = doc.metadata
        title = metadata.get("title") or file_path.stem
        author = metadata.get("author") or "未知"
        total_pages = doc.page_count
        doc.close()

        # 丰富每个 Document 的 metadata
        for doc in documents:
            doc.metadata.update(
                {
                    "source": file_path.name,
                    "title": title,
                    "author": author,
                    "total_pages": total_pages,
                }
            )

        logger.info(
            f"PDF 解析完成: {file_path.name}, "
            f"共 {total_pages} 页, {len(documents)} 个文档片段"
        )

        return documents

    def get_document_info(self, file_path: str | Path) -> dict:
        """获取 PDF 文件的基本信息（不进行完整解析）

        Args:
            file_path: PDF 文件路径

        Returns:
            dict: 包含页数、标题、作者、文件大小等
        """
        import fitz

        file_path = Path(file_path)
        doc = fitz.open(str(file_path))
        metadata = doc.metadata

        info = {
            "pages": doc.page_count,
            "title": metadata.get("title") or file_path.stem,
            "author": metadata.get("author") or "未知",
            "size_bytes": file_path.stat().st_size,
            "filename": file_path.name,
        }

        doc.close()
        return info
