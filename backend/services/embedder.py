"""Embedding 服务 —— 通过阿里云百炼 DashScope 兼容接口调用千问 Embedding 模型"""

from typing import List

from langchain_openai import OpenAIEmbeddings
from loguru import logger

from config import settings


class Embedder:
    """文本向量化服务

    使用阿里云百炼 DashScope 的 OpenAI 兼容接口，
    调用 qwen3.7-text-embedding 模型进行文本向量化。
    """

    def __init__(self):
        self._embeddings: OpenAIEmbeddings | None = None

    @property
    def embeddings(self) -> OpenAIEmbeddings:
        """延迟初始化 Embedding 客户端"""
        if self._embeddings is None:
            logger.info(
                f"初始化 Embedding 模型: {settings.embedding_model} "
                f"via {settings.dashscope_base_url}"
            )
            self._embeddings = OpenAIEmbeddings(
                model=settings.embedding_model,
                api_key=settings.dashscope_api_key,
                base_url=settings.dashscope_base_url,
            )
        return self._embeddings

    def embed_query(self, text: str) -> List[float]:
        """将查询文本向量化

        Args:
            text: 查询文本

        Returns:
            List[float]: 向量表示
        """
        return self.embeddings.embed_query(text)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """批量将文档文本向量化

        Args:
            texts: 文档文本列表

        Returns:
            List[List[float]]: 向量列表
        """
        if not texts:
            return []
        logger.debug(f"批量向量化: {len(texts)} 个文本片段")
        return self.embeddings.embed_documents(texts)


# 全局单例
embedder = Embedder()
