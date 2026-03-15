"""
Contact Address Model
Multiple addresses per contact
"""
import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class AddressType(str, Enum):
    HOME = "home"
    WORK = "work"
    SHIPPING = "shipping"
    BILLING = "billing"


class ContactAddress(Base):
    """
    Address model for contacts
    Each contact can have multiple addresses
    """
    __tablename__ = "contact_addresses"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    contact_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("contacts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    type: Mapped[AddressType] = mapped_column(
        SQLEnum(AddressType),
        default=AddressType.WORK,
        nullable=False
    )
    
    # Address fields
    street1: Mapped[str] = mapped_column(String(255), nullable=False)
    street2: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[str] = mapped_column(String(20), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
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
    contact = relationship("Contact", back_populates="addresses")
    
    def __repr__(self) -> str:
        return f"<Address {self.street1}, {self.city}>"
    
    @property
    def full_address(self) -> str:
        """Get formatted full address"""
        parts = [self.street1]
        if self.street2:
            parts.append(self.street2)
        parts.append(f"{self.city}, {self.state} {self.postal_code}" if self.state else f"{self.city} {self.postal_code}")
        parts.append(self.country)
        return ", ".join(parts)
