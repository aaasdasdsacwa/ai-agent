"""自定义异常与全局异常处理"""

from fastapi import Request
from fastapi.responses import JSONResponse
from models.common import ErrorResponse


class AppException(Exception):
    """应用基础异常"""

    def __init__(self, detail: str, status_code: int = 400):
        self.detail = detail
        self.status_code = status_code


class DocumentNotFoundError(AppException):
    """文档不存在"""

    def __init__(self, document_id: str):
        super().__init__(
            detail=f"文档不存在: {document_id}",
            status_code=404,
        )


class DocumentProcessError(AppException):
    """文档处理失败"""

    def __init__(self, detail: str):
        super().__init__(detail=detail, status_code=500)


class InvalidFileError(AppException):
    """无效文件"""

    def __init__(self, detail: str):
        super().__init__(detail=detail, status_code=400)


async def app_exception_handler(request: Request, exc: AppException):
    """全局异常处理"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(detail=exc.detail).model_dump(),
    )
