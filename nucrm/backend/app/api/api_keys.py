"""
API Keys Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import APIKey, User
from app.api.auth import get_current_user
from app.utils.security import generate_api_key, get_key_prefix

router = APIRouter()


@router.get("")
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List API keys"""
    tenant_id = current_user.tenant_id
    result = await db.execute(select(APIKey).where(APIKey.tenant_id == tenant_id))
    keys = result.scalars().all()
    return {"items": [{"id": str(k.id), "name": k.name, "key_prefix": k.key_prefix, "is_active": k.is_active} for k in keys]}


@router.post("")
async def create_api_key(
    key_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create API key"""
    key, key_hash = generate_api_key()
    
    api_key = APIKey(
        tenant_id=current_user.tenant_id,
        key_hash=key_hash,
        key_prefix=get_key_prefix(key),
        **key_data,
    )
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)
    
    return {"id": str(api_key.id), "name": api_key.name, "key": key, "warning": "Store this key securely. It won't be shown again."}


@router.delete("/{key_id}")
async def revoke_api_key(key_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Revoke API key"""
    result = await db.execute(select(APIKey).where(APIKey.id == key_id))
    key = result.scalar_one_or_none()
    if not key:
        raise HTTPException(status_code=404, detail="API key not found")
    key.is_active = False
    await db.commit()
    return {"message": "API key revoked"}
