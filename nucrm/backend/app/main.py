"""
nucrm - Main FastAPI Application
Industry-standard CRM with multi-tenancy, automation, and robust security
"""
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings
from app.database import init_db, close_db
from app.middleware.auth import AuthMiddleware
from app.middleware.tenant import TenantMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.audit_log import AuditLogMiddleware

# API routers
from app.api import auth, tenants, users, contacts, companies, deals, activities, automation
from app.api import settings as settings_router, webhooks, api_keys, reports, frontend


# ============== Lifespan Context Manager ==============

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    print("🚀 Starting nucrm...")
    print(f"📊 Environment: {settings.APP_ENV}")
    print(f"🔧 Debug: {settings.DEBUG}")
    
    # Initialize database (only for development)
    if settings.DEBUG:
        print("📦 Initializing database tables...")
        await init_db()
    
    print("✅ nucrm is ready!")
    
    yield
    
    # Shutdown
    print("👋 Shutting down nucrm...")
    await close_db()
    print("✅ Shutdown complete")


# ============== Application Factory ==============

def create_app() -> FastAPI:
    """
    Create and configure FastAPI application
    Factory pattern for better testability
    """
    
    app = FastAPI(
        title="nucrm API",
        description="""
        ## nucrm - Robust, Multi-Tenant CRM
        
        **Features:**
        - 🏢 Multi-tenancy with complete data isolation
        - 👥 Contact & Company Management
        - 💰 Deal & Pipeline Tracking
        - 🤖 Automation Engine
        - 📧 Email Integration
        - 📊 Reports & Analytics
        - 🔐 Role-Based Access Control
        - 🔑 API Keys & Webhooks
        - 📝 Audit Logging
        
        **Authentication:**
        - JWT-based authentication
        - Refresh token rotation
        - API key support for integrations
        """,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    
    # ============== Middleware ==============
    
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # GZip compression
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # Custom middleware
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(AuthMiddleware)
    app.add_middleware(TenantMiddleware)
    app.add_middleware(AuditLogMiddleware)
    
    # Request timing middleware
    @app.middleware("http")
    async def add_process_time_header(request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        return response
    
    # ============== Exception Handlers ==============
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Custom validation error handler"""
        errors = []
        for error in exc.errors():
            errors.append({
                "field": ".".join(str(x) for x in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            })
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "validation_error",
                "message": "Request validation failed",
                "errors": errors,
            },
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """General exception handler"""
        if settings.DEBUG:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": "internal_error",
                    "message": str(exc),
                    "path": request.url.path,
                },
            )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "internal_error",
                "message": "An unexpected error occurred",
            },
        )
    
    # ============== Include Routers ==============
    
    # Frontend routes (must be last to avoid conflicts)
    app.include_router(frontend.router, tags=["Frontend"])
    app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
    app.include_router(tenants.router, prefix="/tenants", tags=["Tenants"])
    app.include_router(users.router, prefix="/users", tags=["Users"])
    app.include_router(contacts.router, prefix="/api/contacts", tags=["Contacts"])
    app.include_router(companies.router, prefix="/api/companies", tags=["Companies"])
    app.include_router(deals.router, prefix="/api/deals", tags=["Deals"])
    app.include_router(activities.router, prefix="/api/activities", tags=["Activities"])
    app.include_router(automation.router, prefix="/api/automation", tags=["Automation"])
    app.include_router(settings_router.router, prefix="/api/settings", tags=["Settings"])
    app.include_router(webhooks.router, prefix="/api/webhooks", tags=["Webhooks"])
    app.include_router(api_keys.router, prefix="/api/api-keys", tags=["API Keys"])
    app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
    
    # ============== Health Check ==============
    
    @app.get("/health", tags=["Health"])
    async def health_check():
        """Health check endpoint"""
        return {
            "status": "healthy",
            "app": "nucrm",
            "version": "1.0.0",
            "environment": settings.APP_ENV,
        }
    
    @app.get("/", tags=["Root"])
    async def root():
        """Root endpoint"""
        return {
            "name": "nucrm API",
            "version": "1.0.0",
            "docs": "/docs",
            "redoc": "/redoc",
        }
    
    return app


# Create application instance
app = create_app()


# ============== Main Entry Point ==============

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info" if settings.DEBUG else "warning",
    )
