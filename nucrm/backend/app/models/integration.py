"""
Email, Webhook, API Key, and Audit Log Models
Integrations and security
"""
import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text, Enum as SQLEnum, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict

from app.database import Base


class EmailProvider(str, Enum):
    """Email account providers"""
    IMAP = "imap"
    SMTP = "smtp"
    GMAIL = "gmail"
    OUTLOOK = "outlook"
    SENDGRID = "sendgrid"


class EmailStatus(str, Enum):
    """Email status"""
    SENT = "sent"
    RECEIVED = "received"
    DRAFT = "draft"
    FAILED = "failed"
    QUEUED = "queued"


class EmailAccount(Base):
    """
    Email account integration
    For sending and receiving emails
    """
    __tablename__ = "email_accounts"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    user_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )
    
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    provider: Mapped[EmailProvider] = mapped_column(SQLEnum(EmailProvider), nullable=False)
    
    # Configuration (encrypted in production)
    config: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), nullable=True)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_sync: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    sync_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    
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
    tenant = relationship("Tenant", back_populates="email_accounts")
    emails = relationship("Email", back_populates="email_account")
    
    def __repr__(self) -> str:
        return f"<EmailAccount {self.email}>"


class Email(Base):
    """
    Email message
    Tracks sent and received emails
    """
    __tablename__ = "emails"
    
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
    
    email_account_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("email_accounts.id"),
        nullable=True,
        index=True
    )
    
    # Email headers
    message_id: Mapped[str | None] = mapped_column(String(500), nullable=True, unique=True)
    in_reply_to: Mapped[str | None] = mapped_column(String(500), nullable=True)
    subject: Mapped[str] = mapped_column(String(500), nullable=False)
    
    # Addresses
    from_address: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    to_addresses: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), default=list)
    cc_addresses: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), default=list)
    bcc_addresses: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), default=list)
    
    # Content
    body_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    body_html: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Attachments
    attachments: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), default=list)
    
    # Status
    direction: Mapped[str] = mapped_column(String(20), nullable=False, index=True)  # inbound, outbound
    status: Mapped[EmailStatus] = mapped_column(
        SQLEnum(EmailStatus),
        default=EmailStatus.QUEUED,
        nullable=False,
        index=True
    )
    
    # Tracking
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    opened_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    clicked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    
    # Related entity
    related_to_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    related_to_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
    
    # Relationships
    tenant = relationship("Tenant", back_populates="emails")
    email_account = relationship("EmailAccount", back_populates="emails")
    
    __table_args__ = (
        Index('ix_emails_related', 'related_to_type', 'related_to_id'),
    )
    
    def __repr__(self) -> str:
        return f"<Email {self.subject}>"


class Webhook(Base):
    """
    Outgoing webhook configuration
    Sends events to external URLs
    """
    __tablename__ = "webhooks"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    
    # Events to subscribe to
    events: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=list,
        nullable=True
    )  # ["contact.created", "deal.won", ...]
    
    # Configuration
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    secret: Mapped[str | None] = mapped_column(String(255), nullable=True)  # For HMAC signature
    headers: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    content_type: Mapped[str] = mapped_column(String(50), default="application/json")
    
    # Statistics
    delivery_count: Mapped[int] = mapped_column(Integer, default=0)
    failure_count: Mapped[int] = mapped_column(Integer, default=0)
    last_delivery_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    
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
    tenant = relationship("Tenant", back_populates="webhooks")
    logs = relationship("WebhookLog", back_populates="webhook", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Webhook {self.name}>"


class WebhookLog(Base):
    """
    Webhook delivery log
    """
    __tablename__ = "webhook_logs"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    webhook_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("webhooks.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    payload: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), nullable=True)
    
    # Response
    response_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    response_body: Mapped[str | None] = mapped_column(Text, nullable=True)
    response_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Status
    success: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Timing
    delivered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
    
    # Relationships
    webhook = relationship("Webhook", back_populates="logs")
    
    def __repr__(self) -> str:
        return f"<WebhookLog {self.event_type}>"


class APIKey(Base):
    """
    API key for external integrations
    """
    __tablename__ = "api_keys"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    key_hash: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    key_prefix: Mapped[str] = mapped_column(String(10), nullable=False)  # For display (e.g., "nuc_sk_abc123")
    
    # Permissions
    permissions: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    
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
    tenant = relationship("Tenant", back_populates="api_keys")
    
    def __repr__(self) -> str:
        return f"<APIKey {self.name}>"


class AuditLog(Base):
    """
    Audit log for compliance and debugging
    Records all significant actions
    """
    __tablename__ = "audit_logs"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    # Actor
    user_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )
    user_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
    # Action
    action: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # create, update, delete, login, etc.
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    entity_id: Mapped[str | None] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    
    # Changes
    old_values: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    new_values: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        default=dict,
        nullable=True
    )
    
    # Context
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    request_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Timing
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
    
    # Relationships
    tenant = relationship("Tenant", back_populates="audit_logs")
    
    __table_args__ = (
        Index('ix_audit_logs_entity', 'entity_type', 'entity_id'),
        Index('ix_audit_logs_created', 'created_at'),
    )
    
    def __repr__(self) -> str:
        return f"<AuditLog {self.action}>"
