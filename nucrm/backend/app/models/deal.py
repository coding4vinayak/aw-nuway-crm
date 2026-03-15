"""
Pipeline and Deal Models
Sales pipeline management with stages
"""
import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Boolean, DateTime, Integer, ForeignKey, Numeric, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict

from app.database import Base


class Pipeline(Base):
    """
    Sales pipeline containing stages
    Each tenant can have multiple pipelines
    """
    __tablename__ = "pipelines"
    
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
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    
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
    tenant = relationship("Tenant", back_populates="pipelines")
    stages = relationship("PipelineStage", back_populates="pipeline", cascade="all, delete-orphan", order_by="PipelineStage.position")
    deals = relationship("Deal", back_populates="pipeline")
    
    def __repr__(self) -> str:
        return f"<Pipeline {self.name}>"


class PipelineStage(Base):
    """
    Stage within a pipeline
    Defines the sales process steps
    """
    __tablename__ = "pipeline_stages"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    
    pipeline_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("pipelines.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    probability: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0-100
    
    # Visual
    color: Mapped[str | None] = mapped_column(String(20), nullable=True)
    
    # Stage type
    is_won: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_lost: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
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
    pipeline = relationship("Pipeline", back_populates="stages")
    deals = relationship("Deal", back_populates="stage")
    
    __table_args__ = (
        Index('ix_stages_pipeline_position', 'pipeline_id', 'position', unique=True),
    )
    
    def __repr__(self) -> str:
        return f"<PipelineStage {self.name}>"


class Deal(Base):
    """
    Deal/Opportunity within a pipeline
    Tracks potential revenue through sales stages
    """
    __tablename__ = "deals"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    
    # Tenant & Pipeline
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    pipeline_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("pipelines.id"),
        nullable=False,
        index=True
    )
    
    # Current stage
    stage_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("pipeline_stages.id"),
        nullable=False,
        index=True
    )
    
    # Ownership
    owner_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )
    
    # Relationships
    contact_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("contacts.id"),
        nullable=True,
        index=True
    )
    company_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id"),
        nullable=True,
        index=True
    )
    
    # Deal Information
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Value
    value: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    
    # Probability & Forecasting
    probability: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0-100
    expected_close_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    actual_close_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    
    # Status
    is_won: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    is_lost: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    close_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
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
    
    # Tracking
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    next_step: Mapped[str | None] = mapped_column(Text, nullable=True)
    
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
    stage_changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    tenant = relationship("Tenant", back_populates="deals")
    pipeline = relationship("Pipeline", back_populates="deals")
    stage = relationship("PipelineStage", back_populates="deals")
    owner = relationship("User", foreign_keys=[owner_id], back_populates="owned_deals")
    contact = relationship("Contact", back_populates="deals")
    company = relationship("Company", back_populates="deals")
    activities = relationship("Activity", back_populates="deal")
    
    # Indexes
    __table_args__ = (
        Index('ix_deals_tenant_owner', 'tenant_id', 'owner_id'),
        Index('ix_deals_value', 'tenant_id', 'value'),
        Index('ix_deals_close_date', 'tenant_id', 'expected_close_date'),
    )
    
    def __repr__(self) -> str:
        return f"<Deal {self.name}>"
    
    @property
    def expected_value(self) -> Decimal:
        """Calculate expected value based on probability"""
        return self.value * (self.probability / 100)
    
    @property
    def days_in_stage(self) -> int:
        """Calculate days since stage change"""
        if not self.stage_changed_at:
            return 0
        return (datetime.utcnow() - self.stage_changed_at).days
    
    @property
    def is_stale(self) -> bool:
        """Check if deal hasn't moved in 30+ days"""
        return self.days_in_stage > 30 and not self.is_won and not self.is_lost
