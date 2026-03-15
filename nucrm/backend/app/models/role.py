"""
Role and Permission Models
Fine-grained access control
"""
import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict

from app.database import Base


class Role(Base):
    """
    Custom role definition
    Tenants can create custom roles with specific permissions
    """
    __tablename__ = "roles"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Permissions as JSON
    # Example: {"contacts": ["create", "read", "update"], "deals": ["read"]}
    permissions: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    
    is_system: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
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
    tenant = relationship("Tenant", back_populates="roles")
    users = relationship("User", back_populates="role")
    
    def __repr__(self) -> str:
        return f"<Role {self.name}>"
    
    def has_permission(self, resource: str, action: str) -> bool:
        """Check if role has specific permission"""
        if not self.permissions:
            return False
        
        # Check for wildcard
        if self.permissions.get(resource) == ["*"]:
            return True
        
        # Check specific action
        resource_perms = self.permissions.get(resource, [])
        return action in resource_perms or "*" in resource_perms
