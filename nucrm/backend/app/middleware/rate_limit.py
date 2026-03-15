"""
Rate Limiting Middleware
Protects against abuse and DoS attacks
"""
import time
from collections import defaultdict
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from starlette.responses import JSONResponse

from app.config import settings


class RateLimiter:
    """
    Simple in-memory rate limiter
    For production, use Redis-based rate limiting
    """
    
    def __init__(self):
        # {key: [(timestamp, count)]}
        self.requests: dict[str, list[tuple[float, int]]] = defaultdict(list)
        self.limit = settings.RATE_LIMIT_PER_MINUTE
        self.window = 60  # 1 minute window
    
    def is_allowed(self, key: str) -> bool:
        """Check if request is allowed"""
        now = time.time()
        window_start = now - self.window
        
        # Clean old entries
        self.requests[key] = [
            (ts, count) for ts, count in self.requests[key]
            if ts > window_start
        ]
        
        # Count requests in window
        total_requests = sum(count for _, count in self.requests[key])
        
        if total_requests >= self.limit:
            return False
        
        # Add current request
        self.requests[key].append((now, 1))
        return True
    
    def get_remaining(self, key: str) -> int:
        """Get remaining requests in window"""
        now = time.time()
        window_start = now - self.window
        
        # Clean old entries
        self.requests[key] = [
            (ts, count) for ts, count in self.requests[key]
            if ts > window_start
        ]
        
        total_requests = sum(count for _, count in self.requests[key])
        return max(0, self.limit - total_requests)


# Global rate limiter instance
rate_limiter = RateLimiter()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware
    Limits requests per IP/tenant/user
    """
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Get rate limit key
        key = self._get_rate_limit_key(request)
        
        # Check rate limit
        if not rate_limiter.is_allowed(key):
            return JSONResponse(
                status_code=429,
                content={
                    "error": "rate_limit_exceeded",
                    "message": "Too many requests. Please try again later.",
                },
                headers={
                    "Retry-After": "60",
                    "X-RateLimit-Limit": str(rate_limiter.limit),
                    "X-RateLimit-Remaining": "0",
                },
            )
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        remaining = rate_limiter.get_remaining(key)
        response.headers["X-RateLimit-Limit"] = str(rate_limiter.limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        
        return response
    
    def _get_rate_limit_key(self, request: Request) -> str:
        """Generate rate limit key"""
        # Use tenant ID if available (more granular)
        if hasattr(request.state, 'tenant_id'):
            return f"tenant:{request.state.tenant_id}"
        
        # Use user ID if available
        if hasattr(request.state, 'user_id'):
            return f"user:{request.state.user_id}"
        
        # Fall back to IP address
        client_ip = self._get_client_ip(request)
        return f"ip:{client_ip}"
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        # Check for forwarded headers (behind proxy)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        return request.client.host if request.client else "unknown"
