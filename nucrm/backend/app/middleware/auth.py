"""
Authentication Middleware
Validates JWT tokens and sets user context
"""
import re
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.utils.security import verify_token
from app.config import settings


# Paths that don't require authentication
PUBLIC_PATHS = [
    "/auth/login",
    "/auth/register",
    "/auth/refresh",
    "/auth/forgot-password",
    "/auth/reset-password",
    "/health",
    "/docs",
    "/redoc",
    "/openapi.json",
    "/",
]


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Authentication middleware
    Validates JWT tokens and sets user context on request
    """
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Skip auth for public paths
        if self._is_public_path(request.url.path):
            return await call_next(request)
        
        # Skip auth for WebSocket connections
        if request.url.path.startswith("/ws"):
            return await call_next(request)
        
        # Get token from header or cookie
        token = self._extract_token(request)
        
        if not token:
            raise HTTPException(
                status_code=401,
                detail={
                    "error": "unauthorized",
                    "message": "Authentication required",
                },
            )
        
        # Verify token
        payload = verify_token(token, token_type="access")
        
        if not payload:
            raise HTTPException(
                status_code=401,
                detail={
                    "error": "unauthorized",
                    "message": "Invalid or expired token",
                },
            )
        
        # Set user context on request state
        request.state.user_id = payload.get("user_id")
        request.state.tenant_id = payload.get("tenant_id")
        request.state.email = payload.get("email")
        request.state.role = payload.get("role")
        request.state.permissions = payload.get("permissions", [])
        
        return await call_next(request)
    
    def _is_public_path(self, path: str) -> bool:
        """Check if path doesn't require authentication"""
        # Exact matches
        if path in PUBLIC_PATHS:
            return True
        
        # Prefix matches
        for public_path in PUBLIC_PATHS:
            if path.startswith(public_path):
                return True
        
        return False
    
    def _extract_token(self, request: Request) -> str | None:
        """Extract token from request"""
        # Try Authorization header
        auth_header = request.headers.get("Authorization")
        if auth_header:
            parts = auth_header.split()
            if len(parts) == 2 and parts[0].lower() == "bearer":
                return parts[1]
        
        # Try cookie
        token = request.cookies.get("access_token")
        if token:
            return token
        
        # Try query parameter (for websockets)
        token = request.query_params.get("token")
        if token:
            return token
        
        return None


# Function-based middleware for easier integration
async def auth_middleware(request: Request, call_next):
    """Auth middleware as function"""
    middleware = AuthMiddleware(request.app)
    return await middleware.dispatch(request, call_next)
