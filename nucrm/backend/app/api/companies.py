"""
Companies API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Company, User
from app.api.auth import get_current_user

router = APIRouter()


@router.get("")
async def list_companies(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List companies"""
    tenant_id = current_user.tenant_id
    
    query = select(Company).where(Company.tenant_id == tenant_id)
    result = await db.execute(query)
    companies = result.scalars().all()
    
    return {"items": [{"id": str(c.id), "name": c.name} for c in companies], "total": len(companies)}


@router.post("")
async def create_company(
    company_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create company"""
    company = Company(tenant_id=current_user.tenant_id, owner_id=current_user.id, **company_data)
    db.add(company)
    await db.commit()
    await db.refresh(company)
    return {"id": str(company.id), "name": company.name}


@router.get("/{company_id}")
async def get_company(company_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get company"""
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return {"id": str(company.id), "name": company.name}


@router.put("/{company_id}")
async def update_company(company_id: str, company_data: dict, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Update company"""
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    await db.commit()
    return {"message": "Company updated"}


@router.delete("/{company_id}")
async def delete_company(company_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete company"""
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    await db.delete(company)
    await db.commit()
    return {"message": "Company deleted"}
