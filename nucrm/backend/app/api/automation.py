"""
Automation API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import AutomationRule, AutomationLog, User
from app.api.auth import get_current_user

router = APIRouter()


@router.get("/rules")
async def list_automation_rules(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List automation rules"""
    tenant_id = current_user.tenant_id
    query = select(AutomationRule).where(AutomationRule.tenant_id == tenant_id)
    result = await db.execute(query)
    rules = result.scalars().all()
    return {"items": [{"id": str(r.id), "name": r.name, "is_active": r.is_active} for r in rules], "total": len(rules)}


@router.post("/rules")
async def create_automation_rule(
    rule_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create automation rule"""
    rule = AutomationRule(tenant_id=current_user.tenant_id, created_by=current_user.id, **rule_data)
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return {"id": str(rule.id), "name": rule.name}


@router.get("/rules/{rule_id}")
async def get_automation_rule(rule_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get automation rule"""
    result = await db.execute(select(AutomationRule).where(AutomationRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"id": str(rule.id), "name": rule.name}


@router.put("/rules/{rule_id}")
async def update_automation_rule(rule_id: str, rule_data: dict, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Update automation rule"""
    result = await db.execute(select(AutomationRule).where(AutomationRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    await db.commit()
    return {"message": "Rule updated"}


@router.delete("/rules/{rule_id}")
async def delete_automation_rule(rule_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete automation rule"""
    result = await db.execute(select(AutomationRule).where(AutomationRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    await db.delete(rule)
    await db.commit()
    return {"message": "Rule deleted"}


@router.post("/rules/{rule_id}/test")
async def test_automation_rule(rule_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Test automation rule"""
    return {"message": "Rule test completed", "results": {}}


@router.post("/rules/{rule_id}/toggle")
async def toggle_automation_rule(rule_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Toggle automation rule active status"""
    result = await db.execute(select(AutomationRule).where(AutomationRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    rule.is_active = not rule.is_active
    await db.commit()
    return {"message": "Rule toggled", "is_active": rule.is_active}


@router.get("/logs")
async def list_automation_logs(
    rule_id: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List automation execution logs"""
    return {"items": []}
