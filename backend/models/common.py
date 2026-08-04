"""通用数据模型"""

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """统一错误响应"""
    detail: str


class SuccessResponse(BaseModel):
    """统一成功响应"""
    message: str = "操作成功"
