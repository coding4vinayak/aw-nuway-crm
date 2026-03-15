"""
Tenant Middleware
Resolves and validates tenant for each request
"""
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.database import AsyncSessionLocal
from app.models import Tenant, TenantStatus
from sqlalchemy import select


# Paths that don't require tenant resolution
TENANT_EXEMPT_PATHS = [
    "/auth/register",
    "/health",
    "/docs",
    "/redoc",
    "/openapi.json",
    "/",
]


class TenantMiddleware(BaseHTTPMiddleware):
    """
    Tenant resolution middleware
    Identifies tenant from subdomain, custom domain, header, or token
    """
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Skip tenant resolution for exempt paths
        if self._is_exempt_path(request.url.path):
            return await call_next(request)
        
        tenant = None
        
        # Method 1: Subdomain
        host = request.headers.get("host", "")
        subdomain = self._extract_subdomain(host)
        
        if subdomain:
            tenant = await self._get_tenant_by_subdomain(subdomain)
        
        # Method 2: Custom domain
        if not tenant:
            tenant = await self._get_tenant_by_domain(host)
        
        # Method 3: X-Tenant-ID header (for API clients)
        if not tenant:
            tenant_id = request.headers.get("X-Tenant-ID")
            if tenant_id:
                tenant = await self._get_tenant_by_id(tenant_id)
        
        # Method 4: From token (already validated by auth middleware)
        if not tenant and hasattr(request.state, 'tenant_id'):
            tenant = await self._get_tenant_by_id(request.state.tenant_id)
        
        # Validate tenant
        if not tenant:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "tenant_not_found",
                    "message": "Tenant could not be resolved from request",
                },
            )
        
        if tenant.status != TenantStatus.ACTIVE:
            raise HTTPException(
                status_code=403,
                detail={
                    "error": "tenant_inactive",
                    "message": f"Tenant is {tenant.status.value}",
                },
            )
        
        # Set tenant context on request state
        request.state.tenant = tenant
        request.state.tenant_id = str(tenant.id)
        request.state.tenant_slug = tenant.slug
        
        return await call_next(request)
    
    def _is_exempt_path(self, path: str) -> bool:
        """Check if path is exempt from tenant resolution"""
        for exempt_path in TENANT_EXEMPT_PATHS:
            if path.startswith(exempt_path):
                return True
        return False
    
    def _extract_subdomain(self, host: str) -> str | None:
        """Extract subdomain from host"""
        # Remove port if present
        host = host.split(":")[0]
        
        # Localhost handling
        if "localhost" in host or "127.0.0.1" in host:
            return None
        
        # Extract subdomain (first part before first dot)
        parts = host.split(".")
        if len(parts) >= 2:
            subdomain = parts[0]
            # Ignore www
            if subdomain.lower() != "www":
                return subdomain.lower()
        
        return None
    
    async def _get_tenant_by_subdomain(self, subdomain: str) -> Tenant | None:
        """Get tenant by subdomain"""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Tenant).where(Tenant.subdomain == subdomain)
            )
            return result.scalar_one_or_none()
    
    async def _get_tenant_by_domain(self, domain: str) -> Tenant | None:
        """Get tenant by custom domain"""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Tenant).where(Tenant.custom_domain == domain)
            )
            return result.scalar_one_or_none()
    
    async def _get_tenant_by_id(self, tenant_id: str) -> Tenant | None:
        """Get tenant by ID"""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Tenant).where(Tenant.id == tenant_id)
            )
            return result.scalar_one_or_none()


# Function-based middleware for easier integration
async def tenant_middleware(request: Request, call_next):
    """Tenant middleware as function"""
    middleware = TenantMiddleware(request.app)
    return await middleware.dispatch(request, call_next)
