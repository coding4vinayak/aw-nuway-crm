"""
Contact Model
Core CRM entity for managing leads and contacts
"""
import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Integer, ForeignKey, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict

from app.database import Base


class Contact(Base):
    """
    Contact represents an individual person
    Can be associated with a company and deals
    """
    __tablename__ = "contacts"
    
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
    
    # Ownership
    owner_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )
    
    # Personal Information
    first_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(20), nullable=True)
    title: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Company relationship
    company_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id"),
        nullable=True,
        index=True
    )
    
    # Lead Information
    lead_source: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )  # Website, Referral, Social, etc.
    lead_status: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )  # New, Contacted, Qualified, etc.
    
    # Scoring & Grading
    score: Mapped[int | None] = mapped_column(Integer, default=0, nullable=True)
    grade: Mapped[str | None] = mapped_column(String(10), nullable=True)
    
    # Preferences
    do_not_call: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    do_not_email: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Tags & Custom Fields
    tags: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    custom_fields: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    
    # Social Media
    linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    twitter_handle: Mapped[str | None] = mapped_column(String(100), nullable=True)
    facebook_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Additional Info
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    tenant = relationship("Tenant", back_populates="contacts")
    owner = relationship("User", foreign_keys=[owner_id], back_populates="owned_contacts")
    company = relationship("Company", back_populates="contacts")
    addresses = relationship("ContactAddress", back_populates="contact", cascade="all, delete-orphan")
    deals = relationship("Deal", back_populates="contact")
    activities = relationship("Activity", back_populates="contact")
    
    # Indexes
    __table_args__ = (
        Index('ix_contacts_tenant_owner', 'tenant_id', 'owner_id'),
        Index('ix_contacts_company', 'tenant_id', 'company_id'),
        Index('ix_contacts_email_tenant', 'email', 'tenant_id', unique=True, postgresql_where=(email != None)),
    )
    
    def __repr__(self) -> str:
        return f"<Contact {self.first_name} {self.last_name}>"
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    @property
    def primary_address(self):
        """Get primary address"""
        for addr in self.addresses:
            if addr.is_primary:
                return addr
        return self.addresses[0] if self.addresses else None
