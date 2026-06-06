"""
请求日志中间件
记录每个请求的方法、路径、状态码和耗时
"""
import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("uvicorn.access")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """记录请求日志（方法、路径、状态码、耗时）"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        elapsed = (time.time() - start_time) * 1000  # ms

        # 跳过静态文件和健康检查的详细日志
        path = request.url.path
        if not path.startswith(("/static/", "/media/")):
            logger.info(
                "%s %s → %d (%.1fms)",
                request.method,
                path,
                response.status_code,
                elapsed,
            )

        return response
