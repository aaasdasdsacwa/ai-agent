"""文本切分服务 —— 基于 RecursiveCharacterTextSplitter，针对中英文混合场景优化"""

from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from loguru import logger


class TextChunker:
    """文本切分器

    使用 RecursiveCharacterTextSplitter，支持中英文混合分隔符。
    """

    # 中文友好的分隔符优先级
    CHINESE_SEPARATORS = [
        "\n\n",   # 段落分隔
        "\n",     # 换行
        "。",     # 中文句号
        "！",     # 中文感叹号
        "？",     # 中文问号
        "；",     # 中文分号
        "，",     # 中文逗号
        ".",      # 英文句号
        "!",      # 英文感叹号
        "?",      # 英文问号
        ";",      # 英文分号
        ",",      # 英文逗号
        " ",      # 空格
        "",        # 字符级别
    ]

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Args:
            chunk_size: 每个 chunk 的最大字符数
            chunk_overlap: 相邻 chunk 的重叠字符数
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=self.CHINESE_SEPARATORS,
            length_function=len,
            is_separator_regex=False,
        )

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """将文档列表切分为 chunk

        每个 chunk 继承原始文档的 metadata（页码、来源等）。

        Args:
            documents: 待切分的文档列表

        Returns:
            List[Document]: 切分后的 chunk 列表
        """
        if not documents:
            logger.warning("传入空文档列表，跳过切分")
            return []

        total_chars = sum(len(d.page_content) for d in documents)
        logger.info(
            f"开始切分: {len(documents)} 个文档, "
            f"总计 {total_chars} 字符, "
            f"chunk_size={self.chunk_size}, overlap={self.chunk_overlap}"
        )

        chunks = self._splitter.split_documents(documents)

        logger.info(
            f"切分完成: 生成 {len(chunks)} 个 chunk, "
            f"平均每个 chunk {total_chars // max(len(chunks), 1)} 字符"
        )

        return chunks

    def split_text(self, text: str) -> List[str]:
        """切分单段文本（用于测试或简单场景）

        Args:
            text: 待切分的文本

        Returns:
            List[str]: 切分后的文本片段
        """
        return self._splitter.split_text(text)
