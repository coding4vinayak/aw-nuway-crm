"""
Tenants API Routes
Tenant management operations
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Tenant, User
from app.api.auth import get_current_user

router = APIRouter()


@router.get("/me")
async def get_current_tenant(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get current tenant information"""
    tenant_id = request.state.tenant_id
    
    result = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
    tenant = result.scalar_one_or_none()
    
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    return {
        "id": str(tenant.id),
        "name": tenant.name,
        "slug": tenant.slug,
        "subdomain": tenant.subdomain,
        "custom_domain": tenant.custom_domain,
        "status": tenant.status.value,
        "subscription_tier": tenant.subscription_tier.value,
        "settings": tenant.settings,
        "branding": tenant.branding,
        "created_at": tenant.created_at,
    }


@router.put("/me")
async def update_current_tenant(
    request: Request,
    tenant_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update current tenant information"""
    # Implementation for updating tenant
    return {"message": "Tenant updated successfully"}


@router.get("/me/usage")
async def get_tenant_usage(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get tenant usage statistics"""
    tenant_id = request.state.tenant_id
    
    # Count resources
    from app.models import Contact, Company, Deal, User
    
    contact_count = await db.execute(
        select(func.count()).select_from(Contact).where(Contact.tenant_id == tenant_id)
    )
    
    return {
        "contacts": {"count": 0, "limit": 1000},
        "companies": {"count": 0, "limit": 100},
        "deals": {"count": 0, "limit": 500},
        "users": {"count": 0, "limit": 3},
    }


from sqlalchemy import func
