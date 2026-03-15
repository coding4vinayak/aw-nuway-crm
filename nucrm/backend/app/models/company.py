"""
Company Model
Organizations and businesses associated with contacts and deals
"""
import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Integer, ForeignKey, Text, Numeric, Index, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict

from app.database import Base


class Company(Base):
    """
    Company represents a business or organization
    Can have parent-subsidiary relationships
    """
    __tablename__ = "companies"
    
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
    
    # Company Information
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Parent company (for hierarchies)
    parent_company_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id"),
        nullable=True,
        index=True
    )
    
    # Industry & Classification
    industry: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    sub_industry: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Size & Revenue
    employee_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    annual_revenue: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    
    # Contact Information
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    fax: Mapped[str | None] = mapped_column(String(20), nullable=True)
    
    # Address
    billing_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    shipping_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Social Media
    linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    twitter_handle: Mapped[str | None] = mapped_column(String(100), nullable=True)
    facebook_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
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
    
    # Additional Info
    ticker_symbol: Mapped[str | None] = mapped_column(String(20), nullable=True)
    ownership_type: Mapped[str | None] = mapped_column(String(50), nullable=True)  # Public, Private, Non-profit
    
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
    tenant = relationship("Tenant", back_populates="companies")
    owner = relationship("User", foreign_keys=[owner_id], back_populates="owned_companies")
    parent_company = relationship("Company", remote_side="Company.id", backref="subsidiaries")
    contacts = relationship("Contact", back_populates="company")
    deals = relationship("Deal", back_populates="company")
    activities = relationship("Activity", back_populates="company")
    
    # Indexes
    __table_args__ = (
        Index('ix_companies_tenant_owner', 'tenant_id', 'owner_id'),
        Index('ix_companies_industry', 'tenant_id', 'industry'),
    )
    
    def __repr__(self) -> str:
        return f"<Company {self.name}>"
    
    @property
    def full_address(self) -> str | None:
        """Get formatted billing address"""
        if not self.billing_address:
            return None
        parts = [self.billing_address]
        if self.city:
            parts.append(self.city)
        if self.state:
            parts.append(self.state)
        if self.postal_code:
            parts.append(self.postal_code)
        if self.country:
            parts.append(self.country)
        return ", ".join(parts) if len(parts) > 1 else self.billing_address
