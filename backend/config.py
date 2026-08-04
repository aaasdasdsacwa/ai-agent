"""应用配置管理 —— 基于 pydantic-settings，从 .env 文件和环境变量加载"""

from pathlib import Path

from pydantic_settings import BaseSettings

# 项目根目录（backend/ 的父目录）
PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """应用配置"""

    # ========== 阿里云百炼 (DashScope) API ==========
    dashscope_api_key: str
    dashscope_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    llm_model: str = "qwen-plus"
    embedding_model: str = "qwen3.7-text-embedding"

    # ========== 文本切分 ==========
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # ========== 检索 ==========
    retrieval_top_k: int = 4

    # ========== 存储路径 ==========
    upload_dir: str = str(PROJECT_ROOT / "backend" / "data" / "uploads")
    faiss_index_dir: str = str(PROJECT_ROOT / "backend" / "data" / "faiss_indexes")

    # ========== 服务配置 ==========
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:80"]

    model_config = {
        "env_file": str(PROJECT_ROOT / ".env"),
        "env_file_encoding": "utf-8",
    }


# 全局单例
settings = Settings()
