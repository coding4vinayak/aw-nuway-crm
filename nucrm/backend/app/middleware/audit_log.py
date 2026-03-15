"""
Audit Log Middleware
Logs all significant actions for compliance and debugging
"""
import json
from datetime import datetime
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.database import AsyncSessionLocal
from app.models import AuditLog
from uuid import UUID


# HTTP methods that modify data
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

# Paths to exclude from audit logging
EXCLUDED_PATHS = [
    "/health",
    "/docs",
    "/redoc",
    "/openapi.json",
    "/auth/login",
    "/auth/refresh",
]


class AuditLogMiddleware(BaseHTTPMiddleware):
    """
    Audit logging middleware
    Records all write operations for compliance
    """
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Skip read operations
        if request.method not in WRITE_METHODS:
            return await call_next(request)
        
        # Skip excluded paths
        if self._is_excluded_path(request.url.path):
            return await call_next(request)
        
        # Get response
        response = await call_next(request)
        
        # Log asynchronously (fire and forget)
        # In production, use Celery task for this
        try:
            await self._log_request(request, response)
        except Exception as e:
            # Don't fail request due to audit log errors
            print(f"Audit log error: {e}")
        
        return response
    
    async def _log_request(self, request: Request, response):
        """Log request to audit trail"""
        # Get user info from request state
        user_id = getattr(request.state, 'user_id', None)
        user_email = getattr(request.state, 'email', None)
        tenant_id = getattr(request.state, 'tenant_id', None)
        
        if not tenant_id:
            return
        
        # Determine action from method and path
        action = self._determine_action(request.method, request.url.path)
        
        # Extract entity type and ID from path
        entity_type, entity_id = self._extract_entity_info(request.url.path)
        
        # Get request body (if available)
        # Note: This requires reading body which consumes it
        # In production, use middleware that preserves body
        new_values = None
        old_values = None
        
        # Create audit log entry
        audit_log = AuditLog(
            tenant_id=UUID(tenant_id) if tenant_id else None,
            user_id=UUID(user_id) if user_id else None,
            user_email=user_email,
            action=action,
            entity_type=entity_type,
            entity_id=UUID(entity_id) if entity_id else None,
            old_values=old_values,
            new_values=new_values,
            ip_address=self._get_client_ip(request),
            user_agent=request.headers.get("user-agent"),
        )
        
        # Save to database
        async with AsyncSessionLocal() as session:
            session.add(audit_log)
            await session.commit()
    
    def _is_excluded_path(self, path: str) -> bool:
        """Check if path is excluded from audit logging"""
        for excluded in EXCLUDED_PATHS:
            if path.startswith(excluded):
                return True
        return False
    
    def _determine_action(self, method: str, path: str) -> str:
        """Determine action from HTTP method"""
        action_map = {
            "POST": "create",
            "PUT": "update",
            "PATCH": "update",
            "DELETE": "delete",
        }
        return action_map.get(method, method.lower())
    
    def _extract_entity_info(self, path: str) -> tuple[str | None, str | None]:
        """Extract entity type and ID from path"""
        # Parse path like /api/v1/contacts/123
        parts = path.strip("/").split("/")
        
        # Find entity type (usually after /api/v1/)
        entity_type = None
        entity_id = None
        
        for i, part in enumerate(parts):
            if part in ["api", "v1", "auth", "tenants", "users"]:
                continue
            
            # This might be entity type
            if entity_type is None:
                entity_type = part.rstrip("s")  # contacts -> contact
            
            # Next part might be ID
            if i + 1 < len(parts):
                next_part = parts[i + 1]
                if self._is_uuid(next_part):
                    entity_id = next_part
                    break
        
        return entity_type, entity_id
    
    def _is_uuid(self, value: str) -> bool:
        """Check if value looks like UUID"""
        try:
            UUID(value)
            return True
        except ValueError:
            return False
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"
