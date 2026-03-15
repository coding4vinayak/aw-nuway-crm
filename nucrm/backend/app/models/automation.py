"""
Automation Models
Rule-based automation engine
"""
import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Boolean, DateTime, Integer, ForeignKey, Text, Enum as SQLEnum, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict

from app.database import Base


class TriggerType(str, Enum):
    """Automation trigger types"""
    RECORD_CREATED = "record_created"
    RECORD_UPDATED = "record_updated"
    FIELD_CHANGED = "field_changed"
    DATE_REACHED = "date_reached"
    WEBHOOK = "webhook"
    SCHEDULED = "scheduled"


class ActionType(str, Enum):
    """Automation action types"""
    SEND_EMAIL = "send_email"
    CREATE_TASK = "create_task"
    UPDATE_FIELD = "update_field"
    CREATE_ACTIVITY = "create_activity"
    SEND_WEBHOOK = "send_webhook"
    ASSIGN_OWNER = "assign_owner"
    ADD_TAG = "add_tag"
    REMOVE_TAG = "remove_tag"
    CHANGE_STAGE = "change_stage"
    SEND_SMS = "send_sms"
    SEND_WHATSAPP = "send_whatsapp"
    CREATE_DEAL = "create_deal"
    SEND_NOTIFICATION = "send_notification"


class ExecutionStatus(str, Enum):
    """Automation execution status"""
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    PENDING = "pending"


class AutomationRule(Base):
    """
    Automation rule definition
    Triggers actions based on conditions
    """
    __tablename__ = "automation_rules"
    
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
    
    # Rule definition
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Trigger configuration
    trigger_type: Mapped[TriggerType] = mapped_column(
        SQLEnum(TriggerType),
        nullable=False,
        index=True
    )
    trigger_entity: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # contact, company, deal, activity
    
    # Conditions (JSON structure)
    # Example: [{"field": "lead_source", "operator": "equals", "value": "website"}]
    trigger_conditions: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=list,
        nullable=True
    )
    
    # Actions (JSON structure)
    # Example: [{"action_type": "send_email", "config": {"template": "welcome"}}]
    actions: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=list,
        nullable=True
    )
    
    # Control
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    execution_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Metadata
    created_by: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True
    )
    
    # Statistics
    execution_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    success_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failure_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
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
    last_executed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="automation_rules")
    creator = relationship("User", back_populates="created_automation_rules")
    logs = relationship("AutomationLog", back_populates="rule", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('ix_automation_rules_tenant_entity', 'tenant_id', 'trigger_entity'),
    )
    
    def __repr__(self) -> str:
        return f"<AutomationRule {self.name}>"


class AutomationLog(Base):
    """
    Automation execution log
    Tracks every rule execution
    """
    __tablename__ = "automation_logs"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    
    rule_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("automation_rules.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Execution details
    execution_status: Mapped[ExecutionStatus] = mapped_column(
        SQLEnum(ExecutionStatus),
        nullable=False,
        index=True
    )
    triggered_by: Mapped[str] = mapped_column(String(50), nullable=False)  # created, updated, webhook, scheduled
    triggered_by_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # Data
    input_data: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    output_data: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Timing
    execution_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    executed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
    
    # Relationships
    rule = relationship("AutomationRule", back_populates="logs")
    
    # Indexes
    __table_args__ = (
        Index('ix_automation_logs_rule_status', 'rule_id', 'execution_status'),
        Index('ix_automation_logs_executed_at', 'executed_at'),
    )
    
    def __repr__(self) -> str:
        return f"<AutomationLog {self.id}>"
