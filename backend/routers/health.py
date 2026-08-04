"""健康检查路由"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """系统健康检查"""
    return {"status": "ok", "message": "AI Research Assistant is running"}
