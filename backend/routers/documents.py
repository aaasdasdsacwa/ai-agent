"""文档管理 API —— PDF 上传、列表、详情、删除"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, UploadFile, Depends
from loguru import logger

from config import settings
from core.dependencies import get_pdf_parser, get_chunker, get_vector_store
from core.exceptions import DocumentNotFoundError, InvalidFileError, DocumentProcessError
from models.document import (
    DocumentUploadResponse,
    DocumentInfo,
    DocumentListResponse,
    DocumentDetailResponse,
    DocumentDeleteResponse,
)

router = APIRouter()

# 文档元数据存储文件
METADATA_FILE = Path(settings.faiss_index_dir).parent / "documents_metadata.json"


def _load_metadata() -> dict:
    """加载文档元数据"""
    if not METADATA_FILE.exists():
        return {}
    with open(METADATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_metadata(metadata: dict):
    """保存文档元数据"""
    METADATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    parser=Depends(get_pdf_parser),
    chunker=Depends(get_chunker),
    store=Depends(get_vector_store),
):
    """上传 PDF 并自动完成解析、切分、Embedding、索引"""
    # 验证文件类型
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise InvalidFileError("仅支持 PDF 文件")

    if not file.size or file.size == 0:
        raise InvalidFileError("文件为空")

    document_id = uuid.uuid4().hex[:12]
    logger.info(f"开始处理文档: {file.filename} (id={document_id})")

    # 保存上传文件
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"{document_id}.pdf"

    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise DocumentProcessError(f"文件保存失败: {e}")

    # 解析 PDF
    try:
        documents = parser.parse(str(file_path))
    except Exception as e:
        # 清理已保存的文件
        if file_path.exists():
            file_path.unlink()
        raise DocumentProcessError(f"PDF 解析失败: {e}")

    if not documents:
        if file_path.exists():
            file_path.unlink()
        raise DocumentProcessError("PDF 解析结果为空")

    # 获取文档信息
    doc_info = parser.get_document_info(str(file_path))

    # 切分
    chunks = chunker.split_documents(documents)

    # 创建 FAISS 索引
    try:
        chunks_count = store.create_index(chunks, document_id)
    except Exception as e:
        # 清理
        if file_path.exists():
            file_path.unlink()
        store.delete_index(document_id)
        raise DocumentProcessError(f"索引创建失败: {e}")

    # 保存元数据
    now = datetime.now().isoformat()
    metadata = _load_metadata()
    metadata[document_id] = {
        "document_id": document_id,
        "filename": file.filename,
        "pages": doc_info["pages"],
        "size_bytes": doc_info["size_bytes"],
        "chunks_count": chunks_count,
        "status": "indexed",
        "title": doc_info.get("title"),
        "author": doc_info.get("author"),
        "total_pages": doc_info["pages"],
        "created_at": now,
    }
    _save_metadata(metadata)

    logger.info(f"文档处理完成: {file.filename} (id={document_id}), {chunks_count} chunks")

    return DocumentUploadResponse(
        document_id=document_id,
        filename=file.filename,
        pages=doc_info["pages"],
        size_bytes=doc_info["size_bytes"],
        chunks_count=chunks_count,
        status="indexed",
        title=doc_info.get("title"),
        author=doc_info.get("author"),
        created_at=now,
    )


@router.get("/", response_model=DocumentListResponse)
async def list_documents():
    """获取所有文档列表"""
    metadata = _load_metadata()
    documents = [
        DocumentInfo(**doc)
        for doc in metadata.values()
    ]
    # 按创建时间倒序
    documents.sort(key=lambda d: d.created_at, reverse=True)
    return DocumentListResponse(documents=documents, total=len(documents))


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document(document_id: str):
    """获取文档详情"""
    metadata = _load_metadata()
    if document_id not in metadata:
        raise DocumentNotFoundError(document_id)

    doc = metadata[document_id]
    return DocumentDetailResponse(
        **doc,
        metadata={
            "file_exists": os.path.exists(
                os.path.join(settings.upload_dir, f"{document_id}.pdf")
            ),
            "index_exists": os.path.exists(
                os.path.join(settings.faiss_index_dir, document_id, "index.faiss")
            ),
        },
    )


@router.delete("/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(
    document_id: str,
    store=Depends(get_vector_store),
):
    """删除文档及其索引"""
    metadata = _load_metadata()
    if document_id not in metadata:
        raise DocumentNotFoundError(document_id)

    # 删除 FAISS 索引
    store.delete_index(document_id)

    # 删除上传文件
    file_path = Path(settings.upload_dir) / f"{document_id}.pdf"
    if file_path.exists():
        file_path.unlink()

    # 删除元数据
    del metadata[document_id]
    _save_metadata(metadata)

    logger.info(f"文档已删除: {document_id}")
    return DocumentDeleteResponse(document_id=document_id)
