"""AI Research Assistant — FastAPI 应用入口"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from core.exceptions import AppException, app_exception_handler
from routers import health, documents


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时：创建数据目录
    import os

    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs(settings.faiss_index_dir, exist_ok=True)
    yield
    # 关闭时：清理资源（如有需要）


app = FastAPI(
    title="AI Research Assistant",
    description="基于 RAG 与 Agent 的智能论文研究助手",
    version="1.0.0",
    lifespan=lifespan,
)

# 全局异常处理
app.add_exception_handler(AppException, app_exception_handler)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(health.router, prefix="/api/v1", tags=["健康检查"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["文档管理"])


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "AI Research Assistant",
        "version": "1.0.0",
        "docs": "/docs",
    }
