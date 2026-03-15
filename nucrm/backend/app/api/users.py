"""
Users API Routes
User management operations
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import User, UserRole, UserStatus
from app.api.auth import get_current_user
from app.utils.security import get_password_hash

router = APIRouter()


@router.get("")
async def list_users(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all users in tenant"""
    tenant_id = request.state.tenant_id
    
    query = select(User).where(User.tenant_id == tenant_id)
    
    result = await db.execute(query)
    users = result.scalars().all()
    
    return {
        "items": [
            {
                "id": str(u.id),
                "email": u.email,
                "first_name": u.first_name,
                "last_name": u.last_name,
                "full_name": u.full_name,
                "role": u.role.value,
                "status": u.status.value,
                "created_at": u.created_at,
            }
            for u in users
        ],
        "total": len(users),
    }


@router.post("")
async def create_user(
    user_data: dict,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new user"""
    tenant_id = request.state.tenant_id
    
    # Check if email exists
    existing = await db.execute(select(User).where(User.email == user_data.get("email")))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already exists")
    
    user = User(
        tenant_id=tenant_id,
        email=user_data.get("email"),
        password_hash=get_password_hash(user_data.get("password", "changeme")),
        first_name=user_data.get("first_name"),
        last_name=user_data.get("last_name"),
        role=UserRole(user_data.get("role", "user")),
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return {"id": str(user.id), "email": user.email, "message": "User created"}


@router.get("/{user_id}")
async def get_user(
    user_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get user by ID"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": str(user.id),
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role.value,
        "status": user.status.value,
    }


@router.put("/{user_id}")
async def update_user(
    user_id: str,
    user_data: dict,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update user"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update fields
    for field, value in user_data.items():
        if hasattr(user, field) and field not in ["id", "tenant_id", "created_at"]:
            setattr(user, field, value)
    
    await db.commit()
    return {"message": "User updated"}


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete user"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await db.delete(user)
    await db.commit()
    
    return {"message": "User deleted"}


@router.get("/me")
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    """Get current user profile"""
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "avatar_url": current_user.avatar_url,
        "phone": current_user.phone,
        "title": current_user.title,
        "timezone": current_user.timezone,
        "language": current_user.language,
    }


@router.put("/me")
async def update_current_user_profile(
    profile_data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user profile"""
    for field, value in profile_data.items():
        if hasattr(current_user, field) and field not in ["id", "tenant_id", "role", "status"]:
            setattr(current_user, field, value)
    
    await db.commit()
    return {"message": "Profile updated"}
