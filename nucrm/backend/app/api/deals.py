"""
Deals API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Deal, Pipeline, PipelineStage, User
from app.api.auth import get_current_user

router = APIRouter()


@router.get("")
async def list_deals(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List deals"""
    tenant_id = current_user.tenant_id
    query = select(Deal).where(Deal.tenant_id == tenant_id)
    result = await db.execute(query)
    deals = result.scalars().all()
    return {"items": [{"id": str(d.id), "name": d.name, "value": str(d.value)} for d in deals], "total": len(deals)}


@router.post("")
async def create_deal(
    deal_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create deal"""
    deal = Deal(tenant_id=current_user.tenant_id, owner_id=current_user.id, **deal_data)
    db.add(deal)
    await db.commit()
    await db.refresh(deal)
    return {"id": str(deal.id), "name": deal.name}


@router.get("/{deal_id}")
async def get_deal(deal_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get deal"""
    result = await db.execute(select(Deal).where(Deal.id == deal_id))
    deal = result.scalar_one_or_none()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    return {"id": str(deal.id), "name": deal.name, "value": str(deal.value)}


@router.put("/{deal_id}")
async def update_deal(deal_id: str, deal_data: dict, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Update deal"""
    result = await db.execute(select(Deal).where(Deal.id == deal_id))
    deal = result.scalar_one_or_none()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    await db.commit()
    return {"message": "Deal updated"}


@router.delete("/{deal_id}")
async def delete_deal(deal_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete deal"""
    result = await db.execute(select(Deal).where(Deal.id == deal_id))
    deal = result.scalar_one_or_none()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    await db.delete(deal)
    await db.commit()
    return {"message": "Deal deleted"}


@router.put("/{deal_id}/stage")
async def move_deal_stage(
    deal_id: str,
    stage_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Move deal to different stage"""
    result = await db.execute(select(Deal).where(Deal.id == deal_id))
    deal = result.scalar_one_or_none()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    deal.stage_id = stage_data.get("stage_id")
    await db.commit()
    return {"message": "Deal stage updated"}


@router.get("/kanban/view")
async def get_kanban_view(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get deals in kanban format"""
    return {"pipelines": []}


@router.get("/forecast")
async def get_forecast(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get sales forecast"""
    return {"total_pipeline_value": "0", "weighted_value": "0"}
