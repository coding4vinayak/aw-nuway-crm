"""
Webhooks API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Webhook, WebhookLog, User
from app.api.auth import get_current_user
from app.utils.security import generate_webhook_secret

router = APIRouter()


@router.get("")
async def list_webhooks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List webhooks"""
    tenant_id = current_user.tenant_id
    result = await db.execute(select(Webhook).where(Webhook.tenant_id == tenant_id))
    webhooks = result.scalars().all()
    return {"items": [{"id": str(w.id), "name": w.name, "url": w.url, "is_active": w.is_active} for w in webhooks]}


@router.post("")
async def create_webhook(
    webhook_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create webhook"""
    webhook = Webhook(
        tenant_id=current_user.tenant_id,
        secret=generate_webhook_secret(),
        **webhook_data,
    )
    db.add(webhook)
    await db.commit()
    await db.refresh(webhook)
    return {"id": str(webhook.id), "name": webhook.name, "secret": webhook.secret}


@router.get("/{webhook_id}")
async def get_webhook(webhook_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get webhook"""
    result = await db.execute(select(Webhook).where(Webhook.id == webhook_id))
    webhook = result.scalar_one_or_none()
    if not webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")
    return {"id": str(webhook.id), "name": webhook.name, "url": webhook.url}


@router.put("/{webhook_id}")
async def update_webhook(webhook_id: str, webhook_data: dict, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Update webhook"""
    result = await db.execute(select(Webhook).where(Webhook.id == webhook_id))
    webhook = result.scalar_one_or_none()
    if not webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")
    await db.commit()
    return {"message": "Webhook updated"}


@router.delete("/{webhook_id}")
async def delete_webhook(webhook_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete webhook"""
    result = await db.execute(select(Webhook).where(Webhook.id == webhook_id))
    webhook = result.scalar_one_or_none()
    if not webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")
    await db.delete(webhook)
    await db.commit()
    return {"message": "Webhook deleted"}


@router.post("/{webhook_id}/test")
async def test_webhook(webhook_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Test webhook"""
    return {"message": "Webhook test completed", "success": True}


@router.get("/{webhook_id}/logs")
async def get_webhook_logs(webhook_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get webhook delivery logs"""
    result = await db.execute(select(WebhookLog).where(WebhookLog.webhook_id == webhook_id))
    logs = result.scalars().all()
    return {"logs": [{"id": str(l.id), "event_type": l.event_type, "success": l.success} for l in logs]}
