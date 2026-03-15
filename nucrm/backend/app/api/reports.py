"""
Reports API Routes
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Contact, Company, Deal, Activity, User
from app.api.auth import get_current_user

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get dashboard metrics"""
    tenant_id = current_user.tenant_id
    
    # Get counts
    contact_count = await db.execute(
        select(func.count()).select_from(Contact).where(Contact.tenant_id == tenant_id)
    )
    company_count = await db.execute(
        select(func.count()).select_from(Company).where(Company.tenant_id == tenant_id)
    )
    deal_count = await db.execute(
        select(func.count()).select_from(Deal).where(Deal.tenant_id == tenant_id)
    )
    
    return {
        "contacts": {"total": contact_count.scalar() or 0},
        "companies": {"total": company_count.scalar() or 0},
        "deals": {"total": deal_count.scalar() or 0, "won": 0, "lost": 0},
        "activities": {"pending": 0, "overdue": 0},
    }


@router.get("/sales")
async def get_sales_report(
    start_date: str = None,
    end_date: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get sales report"""
    return {"report": "sales", "data": []}


@router.get("/activities")
async def get_activities_report(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get activities report"""
    return {"report": "activities", "data": []}


@router.get("/users")
async def get_users_report(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get user performance report"""
    return {"report": "users", "data": []}


@router.get("/pipeline")
async def get_pipeline_report(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get pipeline analysis report"""
    return {"report": "pipeline", "data": []}


@router.get("/conversion")
async def get_conversion_report(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get conversion rate report"""
    return {"report": "conversion", "data": []}


@router.post("/custom")
async def generate_custom_report(
    report_config: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate custom report"""
    return {"report": "custom", "data": []}
