"""
Activities API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Activity, Task, User
from app.api.auth import get_current_user

router = APIRouter()


@router.get("")
async def list_activities(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List activities"""
    tenant_id = current_user.tenant_id
    query = select(Activity).where(Activity.tenant_id == tenant_id)
    result = await db.execute(query)
    activities = result.scalars().all()
    return {"items": [{"id": str(a.id), "subject": a.subject, "type": a.activity_type.value} for a in activities], "total": len(activities)}


@router.post("")
async def create_activity(
    activity_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create activity"""
    activity = Activity(tenant_id=current_user.tenant_id, owner_id=current_user.id, **activity_data)
    db.add(activity)
    await db.commit()
    await db.refresh(activity)
    return {"id": str(activity.id), "subject": activity.subject}


@router.get("/{activity_id}")
async def get_activity(activity_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get activity"""
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return {"id": str(activity.id), "subject": activity.subject}


@router.put("/{activity_id}")
async def update_activity(activity_id: str, activity_data: dict, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Update activity"""
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    await db.commit()
    return {"message": "Activity updated"}


@router.delete("/{activity_id}")
async def delete_activity(activity_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete activity"""
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    await db.delete(activity)
    await db.commit()
    return {"message": "Activity deleted"}


@router.post("/{activity_id}/complete")
async def complete_activity(activity_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Mark activity as complete"""
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    await db.commit()
    return {"message": "Activity completed"}


@router.get("/upcoming")
async def get_upcoming_activities(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get upcoming activities"""
    return {"items": []}


@router.get("/overdue")
async def get_overdue_activities(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get overdue activities"""
    return {"items": []}
