"""
Frontend Routes
Serve HTMX frontend pages
"""
from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Contact, Company, Deal, Activity, User
from app.api.auth import get_current_user

router = APIRouter()

# Templates configuration
templates = Jinja2Templates(directory="frontend/templates")


@router.get("/", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Main dashboard"""
    tenant_id = current_user.tenant_id
    
    # Get stats
    contact_count = await db.execute(
        select(func.count()).select_from(Contact).where(Contact.tenant_id == tenant_id)
    )
    company_count = await db.execute(
        select(func.count()).select_from(Company).where(Company.tenant_id == tenant_id)
    )
    deal_count = await db.execute(
        select(func.count()).select_from(Deal).where(Deal.tenant_id == tenant_id)
    )
    
    # Get recent contacts
    recent_contacts_result = await db.execute(
        select(Contact)
        .where(Contact.tenant_id == tenant_id)
        .order_by(Contact.created_at.desc())
        .limit(5)
    )
    recent_contacts = recent_contacts_result.scalars().all()
    
    # Get upcoming activities
    upcoming_activities_result = await db.execute(
        select(Activity)
        .where(Activity.tenant_id == tenant_id, Activity.status == "scheduled")
        .order_by(Activity.due_date.asc())
        .limit(5)
    )
    upcoming_activities = upcoming_activities_result.scalars().all()
    
    return templates.TemplateResponse("pages/dashboard.html", {
        "request": request,
        "user": current_user,
        "stats": {
            "contacts": {"total": contact_count.scalar() or 0},
            "companies": {"total": company_count.scalar() or 0},
            "deals": {"total": deal_count.scalar() or 0, "value": "0"},
            "activities": {"pending": 5, "overdue": 2},
        },
        "recent_contacts": recent_contacts,
        "upcoming_activities": upcoming_activities,
        "pipeline": {
            "total_value": "0",
            "weighted_value": "0",
            "win_rate": "0",
        },
    })


@router.get("/contacts", response_class=HTMLResponse)
async def contacts_page(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Contacts page"""
    tenant_id = current_user.tenant_id
    
    contacts_result = await db.execute(
        select(Contact)
        .where(Contact.tenant_id == tenant_id)
        .order_by(Contact.created_at.desc())
        .limit(50)
    )
    contacts = contacts_result.scalars().all()
    
    return templates.TemplateResponse("pages/contacts.html", {
        "request": request,
        "user": current_user,
        "contacts": contacts,
        "pagination": {"page": 1, "total": len(contacts), "has_next": False},
    })


@router.get("/contacts/partial", response_class=HTMLResponse)
async def contacts_partial(
    request: Request,
    search: str = None,
    page: int = 1,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Contacts list partial (for HTMX)"""
    tenant_id = current_user.tenant_id
    
    query = select(Contact).where(Contact.tenant_id == tenant_id)
    
    if search:
        query = query.where(
            (Contact.first_name.ilike(f"%{search}%")) |
            (Contact.last_name.ilike(f"%{search}%")) |
            (Contact.email.ilike(f"%{search}%"))
        )
    
    query = query.order_by(Contact.created_at.desc()).limit(50)
    result = await db.execute(query)
    contacts = result.scalars().all()
    
    return templates.TemplateResponse("partials/contacts_list.html", {
        "request": request,
        "contacts": contacts,
        "pagination": {"page": page, "total": len(contacts), "has_next": False},
    })


@router.get("/contacts/new", response_class=HTMLResponse)
async def new_contact_form(request: Request):
    """New contact form (modal)"""
    return templates.TemplateResponse("partials/contact_form.html", {
        "request": request,
        "contact": None,
    })


@router.get("/companies", response_class=HTMLResponse)
async def companies_page(request: Request, current_user: User = Depends(get_current_user)):
    """Companies page"""
    return templates.TemplateResponse("pages/companies.html", {
        "request": request,
        "user": current_user,
        "companies": [],
    })


@router.get("/deals", response_class=HTMLResponse)
async def deals_page(request: Request, current_user: User = Depends(get_current_user)):
    """Deals page"""
    return templates.TemplateResponse("pages/deals.html", {
        "request": request,
        "user": current_user,
        "deals": [],
    })


@router.get("/activities", response_class=HTMLResponse)
async def activities_page(request: Request, current_user: User = Depends(get_current_user)):
    """Activities page"""
    return templates.TemplateResponse("pages/activities.html", {
        "request": request,
        "user": current_user,
        "activities": [],
    })


@router.get("/tasks", response_class=HTMLResponse)
async def tasks_page(request: Request, current_user: User = Depends(get_current_user)):
    """Tasks page"""
    return templates.TemplateResponse("pages/tasks.html", {
        "request": request,
        "user": current_user,
        "tasks": [],
    })


@router.get("/automation", response_class=HTMLResponse)
async def automation_page(request: Request, current_user: User = Depends(get_current_user)):
    """Automation page"""
    return templates.TemplateResponse("pages/automation.html", {
        "request": request,
        "user": current_user,
        "rules": [],
    })


@router.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request, current_user: User = Depends(get_current_user)):
    """Reports page"""
    return templates.TemplateResponse("pages/reports.html", {
        "request": request,
        "user": current_user,
    })


@router.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request, current_user: User = Depends(get_current_user)):
    """Settings page"""
    return templates.TemplateResponse("pages/settings.html", {
        "request": request,
        "user": current_user,
    })
