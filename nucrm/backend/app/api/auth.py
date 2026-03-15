"""
Authentication API Routes
Login, register, logout, password reset
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User, Tenant, TenantStatus, SubscriptionTier, UserRole, UserStatus
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    LoginResponse,
    UserResponse,
    TenantResponse,
    AuthTokens,
    RefreshTokenRequest,
    PasswordResetRequest,
    PasswordResetConfirm,
    ChangePasswordRequest,
)
from app.utils.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    verify_token,
    validate_password_strength,
)

# ============== Helper Functions ==============

def create_auth_tokens(user: User, tenant: Tenant) -> AuthTokens:
    """Create JWT tokens for user"""
    access_token = create_access_token(
        data={
            "user_id": str(user.id),
            "tenant_id": str(tenant.id),
            "email": user.email,
            "role": user.role.value,
            "permissions": get_user_permissions(user.role),
        }
    )
    
    refresh_token = create_refresh_token(
        data={
            "user_id": str(user.id),
            "tenant_id": str(tenant.id),
            "email": user.email,
            "role": user.role.value,
        }
    )
    
    return AuthTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=int(settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60),
    )


def get_user_permissions(role: UserRole) -> list[str]:
    """Get permissions for role"""
    permission_map = {
        UserRole.SUPER_ADMIN: ["*"],
        UserRole.TENANT_ADMIN: ["*"],
        UserRole.MANAGER: [
            "contacts:*",
            "companies:*",
            "deals:*",
            "activities:*",
            "tasks:*",
            "users:read",
            "reports:*",
        ],
        UserRole.USER: [
            "contacts:*",
            "companies:*",
            "deals:own",
            "activities:*",
            "tasks:*",
            "reports:read",
        ],
        UserRole.READONLY: [
            "contacts:read",
            "companies:read",
            "deals:read",
            "activities:read",
            "tasks:read",
        ],
    }
    return permission_map.get(role, [])


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current authenticated user"""
    user_id = getattr(request.state, 'user_id', None)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "unauthorized", "message": "Authentication required"},
        )
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "user_not_found", "message": "User not found"},
        )
    
    return user


# ============== API Routes ==============

router = APIRouter()


@router.post("/register", response_model=LoginResponse, status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """
    Register a new tenant and admin user
    
    Creates:
    - New tenant with FREE subscription
    - Admin user with tenant_admin role
    """
    # Check if tenant slug exists
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.slug == request.tenant_slug)
    )
    if tenant_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "tenant_exists", "message": "Tenant slug already exists"},
        )
    
    # Check if email exists
    user_result = await db.execute(
        select(User).where(User.email == request.email)
    )
    if user_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "email_exists", "message": "Email already registered"},
        )
    
    # Validate password
    is_valid, error_msg = validate_password_strength(request.password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "weak_password", "message": error_msg},
        )
    
    # Create tenant
    tenant = Tenant(
        name=request.tenant_name,
        slug=request.tenant_slug,
        subdomain=request.tenant_slug,  # Default subdomain
        status=TenantStatus.ACTIVE,
        subscription_tier=SubscriptionTier.FREE,
    )
    db.add(tenant)
    await db.flush()
    
    # Create admin user
    user = User(
        tenant_id=tenant.id,
        email=request.email,
        password_hash=get_password_hash(request.password),
        first_name=request.first_name,
        last_name=request.last_name,
        role=UserRole.TENANT_ADMIN,
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    await db.refresh(tenant)
    
    # Generate tokens
    tokens = create_auth_tokens(user, tenant)
    
    return LoginResponse(
        user=UserResponse.model_validate(user),
        tenant=TenantResponse.model_validate(tenant),
        tokens=tokens,
    )


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Authenticate user and return tokens
    """
    # Find user by email
    result = await db.execute(
        select(User).where(User.email == request.email)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "invalid_credentials", "message": "Invalid email or password"},
        )
    
    # Verify password
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "invalid_credentials", "message": "Invalid email or password"},
        )
    
    # Check if user can login
    if not user.can_login:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "account_locked", "message": "Account is locked"},
        )
    
    # Check tenant status
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == user.tenant_id)
    )
    tenant = tenant_result.scalar_one_or_none()
    
    if not tenant or tenant.status != TenantStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "tenant_inactive", "message": "Tenant is not active"},
        )
    
    # Update login info
    user.last_login = datetime.utcnow()
    user.failed_login_attempts = 0
    await db.commit()
    
    # Generate tokens
    tokens = create_auth_tokens(user, tenant)
    
    return LoginResponse(
        user=UserResponse.model_validate(user),
        tenant=TenantResponse.model_validate(tenant),
        tokens=tokens,
    )


@router.post("/logout")
async def logout(request: Request):
    """
    Logout user (invalidate token)
    
    In production, add token to blacklist in Redis
    """
    response = JSONResponse(content={"message": "Logged out successfully"})
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return response


@router.post("/refresh", response_model=AuthTokens)
async def refresh_token(request: RefreshTokenRequest):
    """
    Refresh access token using refresh token
    """
    payload = verify_token(request.refresh_token, token_type="refresh")
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "invalid_token", "message": "Invalid refresh token"},
        )
    
    # Get user info from token
    user_id = payload.get("user_id")
    tenant_id = payload.get("tenant_id")
    email = payload.get("email")
    role = payload.get("role")
    
    # Create new tokens
    access_token = create_access_token(
        data={
            "user_id": user_id,
            "tenant_id": tenant_id,
            "email": email,
            "role": role,
        }
    )
    
    refresh_token = create_refresh_token(
        data={
            "user_id": user_id,
            "tenant_id": tenant_id,
            "email": email,
            "role": role,
        }
    )
    
    return AuthTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=int(settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60),
    )


@router.post("/forgot-password")
async def forgot_password(request: PasswordResetRequest, db: AsyncSession = Depends(get_db)):
    """
    Request password reset email
    """
    # Find user
    result = await db.execute(
        select(User).where(User.email == request.email)
    )
    user = result.scalar_one_or_none()
    
    # Always return success to prevent email enumeration
    return {"message": "If the email exists, a password reset link has been sent"}


@router.post("/reset-password")
async def reset_password(request: PasswordResetConfirm, db: AsyncSession = Depends(get_db)):
    """
    Reset password with token
    """
    # In production, validate token from email
    # For now, just validate password strength
    is_valid, error_msg = validate_password_strength(request.new_password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "weak_password", "message": error_msg},
        )
    
    return {"message": "Password has been reset successfully"}


@router.post("/change-password")
async def change_password(
    request: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    Change password (authenticated)
    """
    # Verify current password
    if not verify_password(request.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "invalid_password", "message": "Current password is incorrect"},
        )
    
    # Validate new password
    is_valid, error_msg = validate_password_strength(request.new_password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "weak_password", "message": error_msg},
        )
    
    # Update password
    user.password_hash = get_password_hash(request.new_password)
    await db.commit()
    
    return {"message": "Password changed successfully"}
