"""
Activity and Task Models
Track all interactions and todo items
"""
import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Boolean, DateTime, Integer, ForeignKey, Text, Enum as SQLEnum, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict

from app.database import Base


class ActivityType(str, Enum):
    """Types of activities"""
    CALL = "call"
    EMAIL = "email"
    MEETING = "meeting"
    TASK = "task"
    NOTE = "note"
    WHATSAPP = "whatsapp"
    SMS = "sms"
    LINKEDIN = "linkedin"
    OTHER = "other"


class ActivityStatus(str, Enum):
    """Activity status"""
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class Priority(str, Enum):
    """Priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Direction(str, Enum):
    """Communication direction"""
    INBOUND = "inbound"
    OUTBOUND = "outbound"
    INTERNAL = "internal"


class Activity(Base):
    """
    Activity represents any interaction or event
    Can be related to contacts, companies, or deals
    """
    __tablename__ = "activities"
    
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
    
    # Type & Status
    activity_type: Mapped[ActivityType] = mapped_column(
        SQLEnum(ActivityType),
        nullable=False,
        index=True
    )
    status: Mapped[ActivityStatus] = mapped_column(
        SQLEnum(ActivityStatus),
        default=ActivityStatus.SCHEDULED,
        nullable=False,
        index=True
    )
    priority: Mapped[Priority] = mapped_column(
        SQLEnum(Priority),
        default=Priority.MEDIUM,
        nullable=False
    )
    
    # Content
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Timing
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True, index=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Direction (for communications)
    direction: Mapped[Direction | None] = mapped_column(
        SQLEnum(Direction),
        nullable=True
    )
    
    # Ownership
    owner_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    
    # Related entity (polymorphic relationship)
    related_to_type: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)  # contact, company, deal
    related_to_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    
    # Contact relationship (for quick access)
    contact_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("contacts.id"),
        nullable=True,
        index=True
    )
    
    # Metadata (for type-specific data)
    activity_metadata: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    # Examples:
    # - Call: {phone_number: "...", recording_url: "...", duration: 120}
    # - Email: {message_id: "...", thread_id: "...", has_attachments: true}
    # - Meeting: {location: "...", meeting_url: "...", attendees: [...]}
    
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
    tenant = relationship("Tenant", back_populates="activities")
    owner = relationship("User", back_populates="activities")
    contact = relationship("Contact", back_populates="activities")
    company = relationship("Company", back_populates="activities", uselist=False)
    deal = relationship("Deal", back_populates="activities", uselist=False)
    
    # Indexes
    __table_args__ = (
        Index('ix_activities_tenant_type', 'tenant_id', 'activity_type'),
        Index('ix_activities_tenant_status', 'tenant_id', 'status'),
        Index('ix_activities_related', 'related_to_type', 'related_to_id'),
    )
    
    def __repr__(self) -> str:
        return f"<Activity {self.subject}>"
    
    @property
    def is_overdue(self) -> bool:
        """Check if activity is overdue"""
        if not self.due_date or self.status == ActivityStatus.COMPLETED:
            return False
        return datetime.utcnow() > self.due_date
    
    @property
    def is_today(self) -> bool:
        """Check if activity is due today"""
        if not self.due_date:
            return False
        return self.due_date.date() == datetime.utcnow().date()


class Task(Base):
    """
    Task represents a todo item
    More structured than activities
    """
    __tablename__ = "tasks"
    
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
    
    # Task Details
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Status
    status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False,
        index=True
    )  # pending, in_progress, completed, cancelled
    
    # Priority
    priority: Mapped[Priority] = mapped_column(
        SQLEnum(Priority),
        default=Priority.MEDIUM,
        nullable=False,
        index=True
    )
    
    # Ownership
    owner_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    assignee_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )
    
    # Timing
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True, index=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    
    # Recurrence
    is_recurring: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    recurrence_pattern: Mapped[str | None] = mapped_column(String(50), nullable=True)  # daily, weekly, monthly
    recurrence_end_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    parent_task_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # Related entity
    related_to_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    related_to_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # Contact relationship
    contact_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("contacts.id"),
        nullable=True,
        index=True
    )
    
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
    tenant = relationship("Tenant", back_populates="tasks")
    owner = relationship("User", foreign_keys=[owner_id], back_populates="tasks")
    assignee = relationship("User", foreign_keys=[assignee_id], back_populates="assigned_tasks")
    contact = relationship("Contact", back_populates="tasks")
    
    # Indexes
    __table_args__ = (
        Index('ix_tasks_tenant_owner', 'tenant_id', 'owner_id'),
        Index('ix_tasks_tenant_assignee', 'tenant_id', 'assignee_id'),
    )
    
    def __repr__(self) -> str:
        return f"<Task {self.title}>"
    
    @property
    def is_overdue(self) -> bool:
        """Check if task is overdue"""
        if not self.due_date or self.status == "completed":
            return False
        return datetime.utcnow() > self.due_date
    
    @property
    def is_completed(self) -> bool:
        return self.status == "completed"
