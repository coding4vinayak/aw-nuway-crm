"""
Settings and Custom Fields Models
Tenant-specific configuration
"""
import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Integer, Enum as SQLEnum, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict

from app.database import Base


class FieldType(str, Enum):
    """Custom field types"""
    TEXT = "text"
    NUMBER = "number"
    DATE = "date"
    DATETIME = "datetime"
    SELECT = "select"
    MULTISELECT = "multiselect"
    BOOLEAN = "boolean"
    URL = "url"
    EMAIL = "email"
    PHONE = "phone"
    CURRENCY = "currency"
    PERCENT = "percent"
    TEXTAREA = "textarea"


class TenantSetting(Base):
    """
    Tenant-specific settings
    Key-value store with categories
    """
    __tablename__ = "tenant_settings"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    setting_key: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    setting_value: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        nullable=True
    )
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    
    # Metadata
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_editable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    updated_by: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True
    )
    
    # Timestamps
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    tenant = relationship("Tenant", back_populates="settings_custom")
    
    __table_args__ = (
        Index('ix_tenant_settings_tenant_key', 'tenant_id', 'setting_key', unique=True),
    )
    
    def __repr__(self) -> str:
        return f"<TenantSetting {self.setting_key}>"


class CustomField(Base):
    """
    Custom fields for entities
    Tenants can add custom fields to contacts, companies, deals
    """
    __tablename__ = "custom_fields"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Entity this field applies to
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # contact, company, deal
    
    # Field definition
    field_name: Mapped[str] = mapped_column(String(100), nullable=False)
    field_label: Mapped[str] = mapped_column(String(255), nullable=False)
    field_type: Mapped[FieldType] = mapped_column(
        SQLEnum(FieldType),
        nullable=False
    )
    
    # Options for select/multiselect
    options: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=list,
        nullable=True
    )  # ["Option 1", "Option 2", ...]
    
    # Validation
    is_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_searchable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_unique: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    min_value: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_value: Mapped[int | None] = mapped_column(Integer, nullable=True)
    regex_pattern: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
    # Display
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    help_text: Mapped[str | None] = mapped_column(String(500), nullable=True)
    default_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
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
    tenant = relationship("Tenant", back_populates="custom_fields")
    
    __table_args__ = (
        Index('ix_custom_fields_tenant_entity', 'tenant_id', 'entity_type'),
        Index('ix_custom_fields_tenant_name', 'tenant_id', 'field_name', unique=True),
    )
    
    def __repr__(self) -> str:
        return f"<CustomField {self.field_name}>"
