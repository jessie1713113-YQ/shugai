"""
简单内存速率限制器
用于登录等敏感接口的防暴力破解保护
"""
import time
import threading
from collections import defaultdict
from fastapi import Request, HTTPException, status

# 按 IP 存储请求时间戳: {ip: [timestamp1, timestamp2, ...]}
_request_log: dict[str, list[float]] = defaultdict(list)
_lock = threading.Lock()
_CLEANUP_INTERVAL = 300  # 每 5 分钟清理一次过期记录
_last_cleanup = time.time()


def _cleanup_expired(now: float, window: float) -> None:
    """清理所有 IP 的过期请求记录"""
    for ip in list(_request_log.keys()):
        _request_log[ip] = [t for t in _request_log[ip] if now - t < window]
        if not _request_log[ip]:
            del _request_log[ip]


class RateLimiter:
    """简单的滑动窗口速率限制器"""

    def __init__(self, max_requests: int = 5, window_seconds: float = 60.0):
        """
        Args:
            max_requests: 时间窗口内允许的最大请求数
            window_seconds: 时间窗口长度（秒）
        """
        self.max_requests = max_requests
        self.window = window_seconds

    def is_allowed(self, ip: str) -> bool:
        """检查指定 IP 是否允许请求"""
        now = time.time()

        with _lock:
            # 定期清理
            global _last_cleanup
            if now - _last_cleanup > _CLEANUP_INTERVAL:
                _cleanup_expired(now, self.window)
                _last_cleanup = now

            # 获取该 IP 在窗口内的请求记录
            timestamps = _request_log[ip]
            timestamps = [t for t in timestamps if now - t < self.window]
            _request_log[ip] = timestamps

            if len(timestamps) >= self.max_requests:
                return False

            timestamps.append(now)
            return True


# 登录速率限制器（每分钟最多 5 次）
_login_limiter = RateLimiter(max_requests=5, window_seconds=60.0)


async def rate_limit_login(request: Request) -> None:
    """
    FastAPI 依赖：限制登录接口的请求频率
    用法: Depends(rate_limit_login)
    """
    client_ip = request.client.host if request.client else "unknown"

    if not _login_limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试",
        )
