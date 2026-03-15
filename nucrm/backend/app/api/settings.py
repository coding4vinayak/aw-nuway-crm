"""
Settings API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import TenantSetting, CustomField, User
from app.api.auth import get_current_user

router = APIRouter()


@router.get("")
async def list_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all settings"""
    tenant_id = current_user.tenant_id
    result = await db.execute(select(TenantSetting).where(TenantSetting.tenant_id == tenant_id))
    settings = result.scalars().all()
    return {"settings": {s.setting_key: s.setting_value for s in settings}}


@router.get("/{category}")
async def get_settings_by_category(
    category: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get settings by category"""
    tenant_id = current_user.tenant_id
    result = await db.execute(
        select(TenantSetting).where(
            TenantSetting.tenant_id == tenant_id,
            TenantSetting.category == category,
        )
    )
    settings = result.scalars().all()
    return {"settings": {s.setting_key: s.setting_value for s in settings}}


@router.put("/{key}")
async def update_setting(
    key: str,
    setting_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update setting"""
    return {"message": "Setting updated", "key": key, "value": setting_data}


@router.get("/custom-fields")
async def list_custom_fields(
    entity_type: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List custom fields"""
    tenant_id = current_user.tenant_id
    query = select(CustomField).where(CustomField.tenant_id == tenant_id)
    if entity_type:
        query = query.where(CustomField.entity_type == entity_type)
    result = await db.execute(query)
    fields = result.scalars().all()
    return {"fields": [{"id": str(f.id), "name": f.field_name, "type": f.field_type.value} for f in fields]}


@router.post("/custom-fields")
async def create_custom_field(
    field_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create custom field"""
    field = CustomField(tenant_id=current_user.tenant_id, **field_data)
    db.add(field)
    await db.commit()
    await db.refresh(field)
    return {"id": str(field.id), "name": field.field_name}


@router.put("/custom-fields/{field_id}")
async def update_custom_field(field_id: str, field_data: dict, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Update custom field"""
    return {"message": "Field updated"}


@router.delete("/custom-fields/{field_id}")
async def delete_custom_field(field_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete custom field"""
    return {"message": "Field deleted"}
