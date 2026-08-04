"""向量数据库服务 —— 基于 FAISS 实现文档索引的增删查"""

import os
import shutil
from pathlib import Path
from typing import List, Optional

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from loguru import logger

from config import settings
from services.embedder import embedder


class VectorStore:
    """FAISS 向量数据库封装

    每个文档维护一个独立的 FAISS 索引，便于按文档增删。
    索引持久化到磁盘，支持懒加载。
    """

    def __init__(self):
        self._indexes: dict[str, FAISS] = {}  # 内存缓存: doc_id -> FAISS

    def _get_index_path(self, document_id: str) -> Path:
        """获取索引文件路径"""
        return Path(settings.faiss_index_dir) / f"{document_id}"

    def create_index(self, documents: List[Document], document_id: str) -> int:
        """为文档创建 FAISS 索引

        Args:
            documents: 文档 chunk 列表
            document_id: 文档唯一 ID

        Returns:
            int: 索引中的向量数量
        """
        if not documents:
            raise ValueError("文档列表为空，无法创建索引")

        logger.info(f"开始创建索引: {document_id}, 共 {len(documents)} 个 chunk")

        index = FAISS.from_documents(
            documents=documents,
            embedding=embedder.embeddings,
        )

        # 持久化到磁盘
        save_path = self._get_index_path(document_id)
        save_path.mkdir(parents=True, exist_ok=True)
        index.save_local(str(save_path))

        # 缓存到内存
        self._indexes[document_id] = index

        logger.info(f"索引创建完成: {document_id}, 已保存到 {save_path}")
        return len(documents)

    def load_index(self, document_id: str) -> Optional[FAISS]:
        """从磁盘加载 FAISS 索引

        Args:
            document_id: 文档唯一 ID

        Returns:
            FAISS 或 None（索引不存在时）
        """
        # 先查内存缓存
        if document_id in self._indexes:
            return self._indexes[document_id]

        # 从磁盘加载
        load_path = self._get_index_path(document_id)
        if not load_path.exists():
            logger.warning(f"索引不存在: {document_id}")
            return None

        logger.info(f"从磁盘加载索引: {document_id}")

        # FAISS.load_local 需要 allow_dangerous_deserialization=True
        # 仅在加载自己创建的索引时使用
        index = FAISS.load_local(
            str(load_path),
            embeddings=embedder.embeddings,
            allow_dangerous_deserialization=True,
        )

        self._indexes[document_id] = index
        return index

    def delete_index(self, document_id: str) -> bool:
        """删除文档的 FAISS 索引

        Args:
            document_id: 文档唯一 ID

        Returns:
            bool: 是否成功删除
        """
        # 清除内存缓存
        self._indexes.pop(document_id, None)

        # 删除磁盘文件
        index_path = self._get_index_path(document_id)
        if index_path.exists():
            shutil.rmtree(str(index_path))
            logger.info(f"索引已删除: {document_id}")
            return True

        logger.warning(f"索引文件不存在，无需删除: {document_id}")
        return False

    def search(
        self, query: str, document_ids: List[str], k: int = 4
    ) -> List[Document]:
        """在指定文档的索引中搜索

        Args:
            query: 查询文本
            document_ids: 要搜索的文档 ID 列表
            k: 返回的文档数量

        Returns:
            List[Document]: 检索到的文档 chunk（含相似度分数）
        """
        if not document_ids:
            return []

        all_results = []

        for doc_id in document_ids:
            index = self.load_index(doc_id)
            if index is None:
                continue

            results = index.similarity_search_with_score(query, k=k)
            for doc, score in results:
                doc.metadata["score"] = score
                doc.metadata["document_id"] = doc_id
                all_results.append(doc)

        # 按相似度分数升序排列（FAISS 的 score 越小越相似）
        all_results.sort(key=lambda d: d.metadata.get("score", float("inf")))

        # 取 Top-K
        top_results = all_results[:k]

        logger.info(
            f"检索完成: 查询 '{query[:50]}...', "
            f"从 {len(document_ids)} 个文档中检索到 {len(top_results)} 个结果"
        )

        return top_results

    def list_indexed_documents(self) -> List[str]:
        """列出所有已索引的文档 ID"""
        index_dir = Path(settings.faiss_index_dir)
        if not index_dir.exists():
            return []
        return [
            d.name
            for d in index_dir.iterdir()
            if d.is_dir() and (d / "index.faiss").exists()
        ]


# 全局单例
vector_store = VectorStore()
