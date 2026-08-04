"""文档相关数据模型"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    """文档上传响应"""
    document_id: str
    filename: str
    pages: int
    size_bytes: int
    chunks_count: int
    status: str = "indexed"
    title: Optional[str] = None
    author: Optional[str] = None
    created_at: str


class DocumentInfo(BaseModel):
    """文档列表项"""
    document_id: str
    filename: str
    pages: int
    size_bytes: int
    chunks_count: int
    status: str
    title: Optional[str] = None
    author: Optional[str] = None
    created_at: str


class DocumentListResponse(BaseModel):
    """文档列表响应"""
    documents: list[DocumentInfo]
    total: int


class DocumentDetailResponse(BaseModel):
    """文档详情响应"""
    document_id: str
    filename: str
    pages: int
    size_bytes: int
    chunks_count: int
    status: str
    title: Optional[str] = None
    author: Optional[str] = None
    total_pages: int
    created_at: str
    metadata: dict = Field(default_factory=dict)


class DocumentDeleteResponse(BaseModel):
    """文档删除响应"""
    deleted: bool = True
    document_id: str
