"""
User Model
Authentication and user management
"""
import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Boolean, DateTime, Enum as SQLEnum, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class UserRole(str, Enum):
    """
    User roles with permission hierarchy
    """
    SUPER_ADMIN = "super_admin"      # Platform admin
    TENANT_ADMIN = "tenant_admin"    # Tenant owner/admin
    MANAGER = "manager"              # Team manager
    USER = "user"                    # Regular user
    READONLY = "readonly"            # View-only access


class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class User(Base):
    """
    User model for authentication and authorization
    Each user belongs to a tenant
    """
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    
    # Tenant relationship
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    # Authentication
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Profile
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    title: Mapped[str | None] = mapped_column(String(100), nullable=True)
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Role & Status
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole),
        default=UserRole.USER,
        nullable=False,
        index=True
    )
    status: Mapped[UserStatus] = mapped_column(
        SQLEnum(UserStatus),
        default=UserStatus.ACTIVE,
        nullable=False,
        index=True
    )
    
    # Preferences
    timezone: Mapped[str] = mapped_column(String(50), default="UTC", nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    date_format: Mapped[str] = mapped_column(String(20), default="MM/DD/YYYY", nullable=False)
    time_format: Mapped[str] = mapped_column(String(10), default="12h", nullable=False)
    
    # Security
    two_factor_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    two_factor_secret: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    last_login_ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    failed_login_attempts: Mapped[int] = mapped_column(default=0, nullable=False)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    tenant = relationship("Tenant", back_populates="users")
    owned_contacts = relationship("Contact", back_populates="owner", foreign_keys="Contact.owner_id")
    owned_companies = relationship("Company", back_populates="owner", foreign_keys="Company.owner_id")
    owned_deals = relationship("Deal", back_populates="owner", foreign_keys="Deal.owner_id")
    activities = relationship("Activity", back_populates="owner")
    tasks = relationship("Task", back_populates="owner")
    assigned_tasks = relationship("Task", back_populates="assignee", foreign_keys="Task.assignee_id")
    created_automation_rules = relationship("AutomationRule", back_populates="creator")
    
    def __repr__(self) -> str:
        return f"<User {self.email}>"
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    @property
    def is_active(self) -> bool:
        return self.status == UserStatus.ACTIVE
    
    @property
    def is_locked(self) -> bool:
        """Check if account is locked due to failed attempts"""
        if self.locked_until and datetime.utcnow() < self.locked_until:
            return True
        return False
    
    @property
    def can_login(self) -> bool:
        """Check if user can log in"""
        return self.is_active and not self.is_locked
