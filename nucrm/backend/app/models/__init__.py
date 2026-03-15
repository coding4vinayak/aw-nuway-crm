"""
Models Package
Import all models here for easy access
"""
from app.models.tenant import Tenant, TenantStatus, SubscriptionTier
from app.models.user import User, UserRole, UserStatus
from app.models.contact import Contact
from app.models.contact_address import ContactAddress, AddressType
from app.models.company import Company
from app.models.deal import Deal, Pipeline, PipelineStage
from app.models.activity import Activity, Task, ActivityType, ActivityStatus, Priority, Direction
from app.models.automation import AutomationRule, AutomationLog, TriggerType, ActionType, ExecutionStatus
from app.models.role import Role
from app.models.settings import TenantSetting, CustomField, FieldType
from app.models.integration import (
    EmailAccount,
    Email,
    EmailProvider,
    EmailStatus,
    Webhook,
    WebhookLog,
    APIKey,
    AuditLog,
)

__all__ = [
    # Tenant
    "Tenant",
    "TenantStatus",
    "SubscriptionTier",
    # User
    "User",
    "UserRole",
    "UserStatus",
    # Contact
    "Contact",
    "ContactAddress",
    "AddressType",
    # Company
    "Company",
    # Deal
    "Deal",
    "Pipeline",
    "PipelineStage",
    # Activity
    "Activity",
    "Task",
    "ActivityType",
    "ActivityStatus",
    "Priority",
    "Direction",
    # Automation
    "AutomationRule",
    "AutomationLog",
    "TriggerType",
    "ActionType",
    "ExecutionStatus",
    # Role
    "Role",
    # Settings
    "TenantSetting",
    "CustomField",
    "FieldType",
    # Integration
    "EmailAccount",
    "Email",
    "EmailProvider",
    "EmailStatus",
    "Webhook",
    "WebhookLog",
    "APIKey",
    "AuditLog",
]
