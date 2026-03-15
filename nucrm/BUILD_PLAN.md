# nucrm - Comprehensive CRM Build Plan

> ### A Product of abetworks.in

## 🏢 abetworks.in Product Information

- **Product**: nucrm - Enterprise Multi-Tenant CRM
- **Vendor**: abetworks.in
- **Website**: https://abetworks.in/nucrm
- **Support**: support@abetworks.in

---

## ⚠️ Copyright Notice

> Copyright © 2024 abetworks.in. All rights reserved.
> nucrm is a proprietary product of abetworks.in.

---

## 🎯 Project Vision

Build a **robust, fail-proof, lightweight, and fast** CRM system by **abetworks.in** with complete feature coverage including automation, multi-tenancy, admin controls, and user management.

---

## 📋 Table of Contents

1. [Tech Stack Selection](#1-tech-stack-selection)
2. [System Architecture](#2-system-architecture)
3. [Core Features](#3-core-features)
4. [Database Schema](#4-database-schema)
5. [API Design](#5-api-design)
6. [Frontend Structure](#6-frontend-structure)
7. [Authentication & Authorization](#7-authentication--authorization)
8. [Multi-Tenancy Implementation](#8-multi-tenancy-implementation)
9. [Automation Engine](#9-automation-engine)
10. [Admin Dashboard](#10-admin-dashboard)
11. [User Management](#11-user-management)
12. [Settings & Configuration](#12-settings--configuration)
13. [Data Input/Output](#13-data-inputoutput)
14. [Security Measures](#14-security-measures)
15. [Testing Strategy](#15-testing-strategy)
16. [Deployment Plan](#16-deployment-plan)
17. [Development Phases](#17-development-phases)

---

## 1. Tech Stack Selection

### Backend (Fast, Lightweight, Robust)

| Component | Technology | Reason |
|-----------|-----------|--------|
| **Framework** | **FastAPI** (Python) | Async, auto OpenAPI docs, type-safe, 10x faster than Flask |
| **Database ORM** | **SQLAlchemy 2.0** + **Alembic** | Type-safe migrations, async support |
| **Database** | **PostgreSQL** | Robust, ACID compliant, JSONB support |
| **Cache** | **Redis** | Session storage, rate limiting, task queue |
| **Task Queue** | **Celery** + **Redis** | Background jobs, automation triggers |
| **Validation** | **Pydantic v2** | Built into FastAPI, strict type validation |

### Frontend (Matching Backend Vibe - Fast & Lightweight)

| Component | Technology | Reason |
|-----------|-----------|--------|
| **Framework** | **HTMX** + **Alpine.js** | Lightweight, no build step, matches FastAPI's speed |
| **CSS Framework** | **Tailwind CSS** | Utility-first, fast styling, small bundle |
| **Icons** | **Heroicons** / **Lucide** | Lightweight SVG icons |
| **Charts** | **Chart.js** | Simple, fast, lightweight |
| **Tables** | **DataTables** / **Alpine Tables** | Fast rendering, sorting, pagination |

### Why This Stack Matches in "Vibe"

- **Both are lightweight**: FastAPI (~5MB) + HTMX (~14kb)
- **Both are fast**: Async backend + No virtual DOM frontend
- **Both are simple**: Minimal boilerplate, direct HTML rendering
- **Both are modern**: Type-safe backend, reactive frontend
- **No build complexity**: FastAPI serves, HTMX enhances

### Alternative Frontend (If SPA Needed)

| Component | Technology |
|-----------|-----------|
| **Framework** | **SolidJS** (faster than React, smaller bundle) |
| **UI Library** | **Kobold UI** / **Headless UI** |
| **State** | **Solid Stores** (built-in) |

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │   Admin     │  │   User      │  │   API Clients           │ │
│  │   Dashboard │  │   Portal    │  │   (Webhooks, Integrations)│ │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      REVERSE PROXY (Nginx)                      │
│  • SSL Termination  • Rate Limiting  • Static File Serving      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                          │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    FastAPI Application                     │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐   │  │
│  │  │   Routes    │  │  Services   │  │   Middleware    │   │  │
│  │  │   (API)     │  │   (Logic)   │  │   (Auth, CORS)  │   │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘   │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐   │  │
│  │  │  Templates  │  │   Models    │  │   Schemas       │   │  │
│  │  │  (HTMX)     │  │   (DB)      │  │   (Pydantic)    │   │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘   │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│   PostgreSQL     │ │      Redis       │ │   Celery         │
│   (Primary DB)   │ │   (Cache/Queue)  │ │   Workers        │
│  • Tenants       │ │  • Sessions      │ │  • Automation    │
│  • Users         │ │  • Rate Limit    │ │  • Emails        │
│  • Contacts      │ │  • Pub/Sub       │ │  • Reports       │
│  • Deals         │ │  • Celery Beat   │ │  • Webhooks      │
│  • Activities    │ │                  │ │                  │
└──────────────────┘ └──────────────────┘ └──────────────────┘
```

---

## 3. Core Features

### 3.1 Multi-Tenancy System

```
┌─────────────────────────────────────────────────────────┐
│                    Tenant Isolation                      │
├─────────────────────────────────────────────────────────┤
│  • Database-level isolation (schema per tenant)         │
│  • Row-level security (tenant_id on every table)        │
│  • Complete data segregation                            │
│  • Tenant-specific configuration                        │
│  • Custom domain support per tenant                     │
│  • Tenant branding (logo, colors, name)                 │
└─────────────────────────────────────────────────────────┘
```

**Features:**
- Unlimited tenants
- Tenant onboarding wizard
- Tenant subscription tiers (Free, Pro, Enterprise)
- Tenant usage quotas
- Tenant data export/import

### 3.2 Contact Management

```
┌─────────────────────────────────────────────────────────┐
│                    Contact Features                      │
├─────────────────────────────────────────────────────────┤
│  • Create, Read, Update, Delete contacts                │
│  • Bulk import (CSV, Excel, vCard)                      │
│  • Bulk export (CSV, Excel, PDF)                        │
│  • Contact segmentation/tags                            │
│  • Contact merging (duplicate detection)                │
│  • Contact activity timeline                            │
│  • Custom fields per tenant                             │
│  • Contact scoring/grading                              │
│  • Contact ownership assignment                         │
│  • Contact relationships (family, business)             │
└─────────────────────────────────────────────────────────┘
```

### 3.3 Company/Organization Management

```
┌─────────────────────────────────────────────────────────┐
│                   Company Features                       │
├─────────────────────────────────────────────────────────┤
│  • Company profiles with hierarchies                    │
│  • Parent-subsidiary relationships                      │
│  • Company contacts linkage                             │
│  • Revenue, employee count tracking                     │
│  • Industry classification                              │
│  • Company website, social links                        │
│  • Company activity feed                                │
└─────────────────────────────────────────────────────────┘
```

### 3.4 Deal/Pipeline Management

```
┌─────────────────────────────────────────────────────────┐
│                    Pipeline Features                     │
├─────────────────────────────────────────────────────────┤
│  • Visual Kanban board                                  │
│  • Multiple pipelines per tenant                        │
│  • Custom pipeline stages                               │
│  • Drag-and-drop deal movement                          │
│  • Deal value tracking                                  │
│  • Probability-based forecasting                        │
│  • Expected revenue calculation                         │
│  • Deal age tracking                                    │
│  • Stalled deal alerts                                  │
│  • Pipeline velocity metrics                            │
│  • Win/Loss analysis                                    │
└─────────────────────────────────────────────────────────┘
```

### 3.5 Activity Tracking

```
┌─────────────────────────────────────────────────────────┐
│                    Activity Types                        │
├─────────────────────────────────────────────────────────┤
│  • Calls (inbound/outbound/missed)                      │
│  • Emails (sent/received/opened/clicked)                │
│  • Meetings (scheduled/completed/cancelled)             │
│  • Tasks (pending/completed/overdue)                    │
│  • Notes (internal/customer-facing)                     │
│  • WhatsApp messages                                    │
│  • SMS messages                                         │
│  • Social media interactions                            │
│  • Custom activities                                    │
└─────────────────────────────────────────────────────────┘
```

### 3.6 Task Management

```
┌─────────────────────────────────────────────────────────┐
│                     Task Features                        │
├─────────────────────────────────────────────────────────┤
│  • Task creation with due dates                         │
│  • Task priorities (Low, Medium, High, Urgent)          │
│  • Task assignment to users                             │
│  • Task reminders (email, push, SMS)                    │
│  • Recurring tasks                                      │
│  • Task templates                                       │
│  • Task completion tracking                             │
│  • Task dependencies                                    │
│  • Task comments                                        │
│  • Task attachments                                     │
└─────────────────────────────────────────────────────────┘
```

---

## 4. Database Schema

### Core Tables

```sql
-- TENANCY
tenants (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    slug VARCHAR(50) UNIQUE,
    subdomain VARCHAR(50),
    custom_domain VARCHAR(255),
    status ENUM('active', 'suspended', 'deleted'),
    subscription_tier ENUM('free', 'pro', 'enterprise'),
    settings JSONB,
    branding JSONB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

-- USERS & AUTH
users (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    email VARCHAR(255),
    password_hash VARCHAR(255),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    role ENUM('super_admin', 'tenant_admin', 'manager', 'user', 'readonly'),
    status ENUM('active', 'inactive', 'suspended'),
    avatar_url VARCHAR(500),
    phone VARCHAR(20),
    timezone VARCHAR(50),
    language VARCHAR(10),
    last_login TIMESTAMP,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

roles (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(100),
    permissions JSONB,
    is_system BOOLEAN,
    created_at TIMESTAMP
)

role_permissions (
    id UUID PRIMARY KEY,
    role_id UUID REFERENCES roles(id),
    resource VARCHAR(100),
    action ENUM('create', 'read', 'update', 'delete', 'export', 'import'),
    scope ENUM('all', 'own', 'team', 'custom')
)

-- CONTACTS
contacts (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    owner_id UUID REFERENCES users(id),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255),
    phone VARCHAR(20),
    mobile VARCHAR(20),
    title VARCHAR(100),
    company_id UUID REFERENCES companies(id),
    lead_source VARCHAR(100),
    lead_status VARCHAR(100),
    score INTEGER,
    grade VARCHAR(10),
    tags JSONB,
    custom_fields JSONB,
    do_not_call BOOLEAN,
    do_not_email BOOLEAN,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

contact_addresses (
    id UUID PRIMARY KEY,
    contact_id UUID REFERENCES contacts(id),
    type ENUM('home', 'work', 'shipping', 'billing'),
    street1 VARCHAR(255),
    street2 VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    postal_code VARCHAR(20),
    country VARCHAR(100),
    is_primary BOOLEAN
)

-- COMPANIES
companies (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    owner_id UUID REFERENCES users(id),
    name VARCHAR(255),
    parent_company_id UUID REFERENCES companies(id),
    industry VARCHAR(100),
    annual_revenue DECIMAL(15,2),
    employee_count INTEGER,
    website VARCHAR(255),
    phone VARCHAR(20),
    description TEXT,
    tags JSONB,
    custom_fields JSONB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

-- DEALS & PIPELINES
pipelines (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(100),
    description TEXT,
    is_default BOOLEAN,
    currency VARCHAR(10),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

pipeline_stages (
    id UUID PRIMARY KEY,
    pipeline_id UUID REFERENCES pipelines(id),
    name VARCHAR(100),
    position INTEGER,
    probability DECIMAL(5,2),
    color VARCHAR(20),
    is_won BOOLEAN,
    is_lost BOOLEAN
)

deals (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    pipeline_id UUID REFERENCES pipelines(id),
    stage_id UUID REFERENCES pipeline_stages(id),
    owner_id UUID REFERENCES users(id),
    contact_id UUID REFERENCES contacts(id),
    company_id UUID REFERENCES companies(id),
    name VARCHAR(255),
    value DECIMAL(15,2),
    currency VARCHAR(10),
    probability DECIMAL(5,2),
    expected_close_date DATE,
    actual_close_date DATE,
    close_reason TEXT,
    is_won BOOLEAN,
    is_lost BOOLEAN,
    tags JSONB,
    custom_fields JSONB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

-- ACTIVITIES
activities (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    activity_type ENUM('call', 'email', 'meeting', 'task', 'note', 'whatsapp', 'sms'),
    subject VARCHAR(255),
    description TEXT,
    status ENUM('scheduled', 'completed', 'cancelled', 'no_show'),
    priority ENUM('low', 'medium', 'high', 'urgent'),
    due_date TIMESTAMP,
    completed_at TIMESTAMP,
    owner_id UUID REFERENCES users(id),
    related_to_type VARCHAR(50),
    related_to_id UUID,
    direction ENUM('inbound', 'outbound', 'internal'),
    metadata JSONB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

-- AUTOMATION
automation_rules (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(255),
    description TEXT,
    trigger_type ENUM('record_created', 'record_updated', 'field_changed', 'date_reached', 'webhook'),
    trigger_entity VARCHAR(50),
    trigger_conditions JSONB,
    actions JSONB,
    is_active BOOLEAN,
    execution_order INTEGER,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

automation_logs (
    id UUID PRIMARY KEY,
    rule_id UUID REFERENCES automation_rules(id),
    execution_status ENUM('success', 'failed', 'skipped'),
    triggered_by VARCHAR(50),
    triggered_by_id UUID,
    input_data JSONB,
    output_data JSONB,
    error_message TEXT,
    executed_at TIMESTAMP
)

-- EMAIL INTEGRATION
email_accounts (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    email VARCHAR(255),
    provider ENUM('imap', 'gmail', 'outlook', 'smtp'),
    config JSONB,
    is_active BOOLEAN,
    last_sync TIMESTAMP,
    created_at TIMESTAMP
)

emails (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    email_account_id UUID REFERENCES email_accounts(id),
    message_id VARCHAR(500),
    subject VARCHAR(500),
    from_address VARCHAR(255),
    to_addresses JSONB,
    cc_addresses JSONB,
    bcc_addresses JSONB,
    body_text TEXT,
    body_html TEXT,
    direction ENUM('inbound', 'outbound'),
    status ENUM('sent', 'received', 'draft', 'failed'),
    sent_at TIMESTAMP,
    opened_at TIMESTAMP,
    related_to_type VARCHAR(50),
    related_to_id UUID,
    created_at TIMESTAMP
)

-- SETTINGS & CONFIGURATION
tenant_settings (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    setting_key VARCHAR(100),
    setting_value JSONB,
    category VARCHAR(50),
    updated_by UUID REFERENCES users(id),
    updated_at TIMESTAMP
)

custom_fields (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    entity_type VARCHAR(50),
    field_name VARCHAR(100),
    field_type ENUM('text', 'number', 'date', 'select', 'multiselect', 'boolean', 'url', 'email', 'phone'),
    is_required BOOLEAN,
    is_searchable BOOLEAN,
    options JSONB,
    position INTEGER,
    created_at TIMESTAMP
)

-- AUDIT LOG
audit_logs (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    action VARCHAR(50),
    entity_type VARCHAR(50),
    entity_id UUID,
    old_values JSONB,
    new_values JSONB,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP
)

-- API & WEBHOOKS
api_keys (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(100),
    key_hash VARCHAR(255),
    permissions JSONB,
    expires_at TIMESTAMP,
    last_used_at TIMESTAMP,
    created_at TIMESTAMP
)

webhooks (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(100),
    url VARCHAR(500),
    events JSONB,
    is_active BOOLEAN,
    secret VARCHAR(255),
    headers JSONB,
    created_at TIMESTAMP
)

webhook_logs (
    id UUID PRIMARY KEY,
    webhook_id UUID REFERENCES webhooks(id),
    event_type VARCHAR(100),
    payload JSONB,
    response_status INTEGER,
    response_body TEXT,
    delivered_at TIMESTAMP
)
```

---

## 5. API Design

### RESTful API Structure

```
Base URL: /api/v1

AUTHENTICATION
POST   /auth/register          # Tenant registration
POST   /auth/login             # User login
POST   /auth/logout            # User logout
POST   /auth/refresh           # Refresh token
POST   /auth/forgot-password   # Password reset request
POST   /auth/reset-password    # Password reset
POST   /auth/verify-email      # Email verification

TENANTS
GET    /tenants/me             # Current tenant info
PUT    /tenants/me             # Update tenant
GET    /tenants/me/usage       # Usage statistics
POST   /tenants/me/branding    # Update branding
DELETE /tenants/me             # Delete tenant (soft)

USERS
GET    /users                  # List users (paginated)
POST   /users                  # Create user
GET    /users/:id              # Get user
PUT    /users/:id              # Update user
DELETE /users/:id              # Delete user
POST   /users/:id/activate     # Activate user
POST   /users/:id/deactivate   # Deactivate user
PUT    /users/:id/role         # Change role
GET    /users/me               # Current user
PUT    /users/me               # Update profile
PUT    /users/me/password      # Change password
PUT    /users/me/preferences   # Update preferences

CONTACTS
GET    /contacts               # List contacts (filterable, sortable)
POST   /contacts               # Create contact
GET    /contacts/:id           # Get contact
PUT    /contacts/:id           # Update contact
DELETE /contacts/:id           # Delete contact
POST   /contacts/bulk          # Bulk create
PUT    /contacts/bulk          # Bulk update
DELETE /contacts/bulk          # Bulk delete
POST   /contacts/import        # Import CSV/Excel
GET    /contacts/export        # Export CSV/Excel
POST   /contacts/:id/merge     # Merge contacts
GET    /contacts/:id/timeline  # Activity timeline
POST   /contacts/:id/score     # Recalculate score

COMPANIES
GET    /companies              # List companies
POST   /companies              # Create company
GET    /companies/:id          # Get company
PUT    /companies/:id          # Update company
DELETE /companies/:id          # Delete company
GET    /companies/:id/contacts # Company contacts
GET    /companies/:id/deals    # Company deals

PIPELINES & DEALS
GET    /pipelines              # List pipelines
POST   /pipelines              # Create pipeline
PUT    /pipelines/:id          # Update pipeline
DELETE /pipelines/:id          # Delete pipeline
GET    /pipelines/:id/stages   # Get stages
POST   /pipelines/:id/stages   # Add stage
PUT    /stages/:id             # Update stage
DELETE /stages/:id             # Delete stage

GET    /deals                  # List deals
POST   /deals                  # Create deal
GET    /deals/:id              # Get deal
PUT    /deals/:id              # Update deal
DELETE /deals/:id              # Delete deal
PUT    /deals/:id/stage        # Move deal stage
POST   /deals/:id/won          # Mark as won
POST   /deals/:id/lost         # Mark as lost
GET    /deals/:id/activity     # Deal activity
GET    /deals/kanban           # Kanban view
GET    /deals/funnel           # Funnel report
GET    /deals/forecast         # Revenue forecast

ACTIVITIES
GET    /activities             # List activities
POST   /activities             # Create activity
GET    /activities/:id         # Get activity
PUT    /activities/:id         # Update activity
DELETE /activities/:id         # Delete activity
POST   /activities/:id/complete # Complete activity
GET    /activities/upcoming    # Upcoming activities
GET    /activities/overdue     # Overdue activities

TASKS
GET    /tasks                  # List tasks
POST   /tasks                  # Create task
GET    /tasks/:id              # Get task
PUT    /tasks/:id              # Update task
DELETE /tasks/:id              # Delete task
POST   /tasks/:id/complete     # Complete task
GET    /tasks/dashboard        # Task dashboard

AUTOMATION
GET    /automation/rules       # List automation rules
POST   /automation/rules       # Create rule
GET    /automation/rules/:id   # Get rule
PUT    /automation/rules/:id   # Update rule
DELETE /automation/rules/:id   # Delete rule
POST   /automation/rules/:id/test # Test rule
POST   /automation/rules/:id/toggle # Toggle active
GET    /automation/logs        # Execution logs
GET    /automation/logs/:id    # Get log details

EMAIL
GET    /email/accounts         # List email accounts
POST   /email/accounts         # Add email account
PUT    /email/accounts/:id     # Update account
DELETE /email/accounts/:id     # Delete account
POST   /email/accounts/:id/sync # Sync emails
GET    /emails                 # List emails
POST   /emails                 # Send email
GET    /emails/:id             # Get email
POST   /emails/:id/reply       # Reply to email
POST   /emails/:id/forward     # Forward email
POST   /emails/:id/track       # Track open/click

SETTINGS
GET    /settings               # List all settings
GET    /settings/:category     # Get settings by category
PUT    /settings/:key          # Update setting
GET    /settings/custom-fields # List custom fields
POST   /settings/custom-fields # Create custom field
PUT    /settings/custom-fields/:id # Update field
DELETE /settings/custom-fields/:id # Delete field

ROLES & PERMISSIONS
GET    /roles                  # List roles
POST   /roles                  # Create role
GET    /roles/:id              # Get role
PUT    /roles/:id              # Update role
DELETE /roles/:id              # Delete role
GET    /roles/:id/permissions  # Get permissions
PUT    /roles/:id/permissions  # Update permissions

REPORTS
GET    /reports/dashboard      # Dashboard metrics
GET    /reports/sales          # Sales report
GET    /reports/activities     # Activities report
GET    /reports/users          # User performance
GET    /reports/pipeline       # Pipeline analysis
GET    /reports/conversion     # Conversion rates
POST   /reports/custom         # Custom report

WEBHOOKS
GET    /webhooks               # List webhooks
POST   /webhooks               # Create webhook
GET    /webhooks/:id           # Get webhook
PUT    /webhooks/:id           # Update webhook
DELETE /webhooks/:id           # Delete webhook
POST   /webhooks/:id/test      # Test webhook
GET    /webhooks/:id/logs      # Delivery logs

API KEYS
GET    /api-keys               # List API keys
POST   /api-keys               # Create API key
DELETE /api-keys/:id           # Revoke API key

AUDIT
GET    /audit-logs             # List audit logs
GET    /audit-logs/:id         # Get log details
GET    /audit-logs/export      # Export audit logs
```

---

## 6. Frontend Structure

### Directory Structure

```
nucrm/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Settings
│   │   ├── database.py          # DB connection
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── tenant.py
│   │   │   ├── user.py
│   │   │   ├── contact.py
│   │   │   ├── company.py
│   │   │   ├── deal.py
│   │   │   ├── activity.py
│   │   │   ├── automation.py
│   │   │   └── ...
│   │   ├── schemas/             # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── tenant.py
│   │   │   ├── user.py
│   │   │   ├── contact.py
│   │   │   └── ...
│   │   ├── api/                 # API routes
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── tenants.py
│   │   │   ├── users.py
│   │   │   ├── contacts.py
│   │   │   └── ...
│   │   ├── services/            # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── contact_service.py
│   │   │   ├── automation_service.py
│   │   │   └── ...
│   │   ├── middleware/          # Custom middleware
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── tenant.py
│   │   │   └── rate_limit.py
│   │   ├── utils/               # Utilities
│   │   │   ├── __init__.py
│   │   │   ├── security.py
│   │   │   ├── email.py
│   │   │   └── helpers.py
│   │   └── templates/           # HTMX templates
│   │       ├── base.html
│   │       ├── layouts/
│   │       ├── partials/
│   │       └── pages/
│   ├── alembic/                 # Migrations
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   │   ├── tailwind.css
│   │   │   └── custom.css
│   │   ├── js/
│   │   │   ├── htmx.min.js
│   │   │   ├── alpine.min.js
│   │   │   └── app.js
│   │   └── images/
│   └── templates/
│       ├── base.html
│       ├── auth/
│       ├── dashboard/
│       ├── contacts/
│       ├── companies/
│       ├── deals/
│       ├── activities/
│       ├── automation/
│       ├── settings/
│       └── admin/
│
├── celery_worker/
│   ├── __init__.py
│   ├── tasks.py
│   └── celery_config.py
│
├── docker-compose.yml
├── .env.example
└── README.md
```

### Template Structure (HTMX)

```html
<!-- base.html -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}nucrm{% endblock %}</title>
    <script src="/static/js/htmx.min.js"></script>
    <script src="/static/js/alpine.min.js" defer></script>
    <link href="/static/css/tailwind.css" rel="stylesheet">
</head>
<body class="bg-gray-100">
    {% include 'partials/sidebar.html' %}
    {% include 'partials/header.html' %}
    <main>
        {% block content %}{% endblock %}
    </main>
    {% include 'partials/toast.html' %}
</body>
</html>
```

### HTMX Component Example

```html
<!-- contacts/list.html -->
<div id="contacts-table" 
     hx-get="/api/contacts"
     hx-trigger="load, searchUpdated from:body"
     hx-swap="innerHTML">
    
    <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
            <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    <input type="checkbox" @click="$dispatch('selectAll', $event.target.checked)">
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase cursor-pointer"
                    hx-get="/api/contacts?sort=name"
                    hx-trigger="click"
                    hx-target="#contacts-table">
                    Name
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Phone</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Company</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
            </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
            {% for contact in contacts %}
            <tr class="hover:bg-gray-50">
                <td class="px-6 py-4">
                    <input type="checkbox" name="contact_ids" value="{{ contact.id }}">
                </td>
                <td class="px-6 py-4">
                    <a href="/contacts/{{ contact.id }}" 
                       class="text-blue-600 hover:text-blue-900"
                       hx-get="/contacts/{{ contact.id }}/partial"
                       hx-target="#main-content">
                        {{ contact.first_name }} {{ contact.last_name }}
                    </a>
                </td>
                <td class="px-6 py-4">{{ contact.email }}</td>
                <td class="px-6 py-4">{{ contact.phone }}</td>
                <td class="px-6 py-4">{{ contact.company.name if contact.company else '-' }}</td>
                <td class="px-6 py-4">
                    <button class="text-blue-600 hover:text-blue-900"
                            hx-get="/contacts/{{ contact.id }}/edit"
                            hx-target="#modal-content"
                            onclick="document.getElementById('modal').classList.remove('hidden')">
                        Edit
                    </button>
                    <button class="text-red-600 hover:text-red-900 ml-2"
                            hx-delete="/api/contacts/{{ contact.id }}"
                            hx-confirm="Are you sure?"
                            hx-target="#contacts-table">
                        Delete
                    </button>
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    
    <!-- Pagination -->
    <div class="mt-4">
        {% if has_next %}
        <button hx-get="/api/contacts?page={{ page + 1 }}"
                hx-trigger="click"
                hx-target="#contacts-table"
                class="px-4 py-2 bg-blue-600 text-white rounded">
            Next Page
        </button>
        {% endif %}
    </div>
</div>
```

---

## 7. Authentication & Authorization

### Authentication Flow

```
┌─────────────────────────────────────────────────────────────┐
│                   Authentication System                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. REGISTRATION                                             │
│     ┌────────┐    ┌─────────┐    ┌────────────┐            │
│     │ Sign Up│───>│ Verify  │───>│ Create     │            │
│     │ Form   │    │ Email   │    │ Tenant+User│            │
│     └────────┘    └─────────┘    └────────────┘            │
│                                                              │
│  2. LOGIN                                                    │
│     ┌────────┐    ┌─────────┐    ┌────────────┐            │
│     │ Login  │───>│ Validate│───>│ Generate   │            │
│     │ Form   │    │ Creds   │    │ JWT Tokens │            │
│     └────────┘    └─────────┘    └────────────┘            │
│                                                              │
│  3. TOKEN STRUCTURE                                          │
│     Access Token: 15 minutes (JWT)                           │
│     Refresh Token: 7 days (HTTP-only cookie)                 │
│     Payload: {user_id, tenant_id, role, permissions}         │
│                                                              │
│  4. SESSION MANAGEMENT                                       │
│     • Redis-backed sessions                                  │
│     • Concurrent session limits                              │
│     • Session revocation                                     │
│     • Activity-based timeout                                 │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Role-Based Access Control (RBAC)

```python
# Permission hierarchy
PERMISSIONS = {
    'super_admin': {
        'description': 'Platform administrator',
        'permissions': ['*']  # All permissions across all tenants
    },
    'tenant_admin': {
        'description': 'Tenant owner/admin',
        'permissions': ['*']  # All permissions within tenant
    },
    'manager': {
        'description': 'Team manager',
        'permissions': [
            'contacts:*',
            'companies:*',
            'deals:*',
            'activities:*',
            'tasks:*',
            'users:read',
            'reports:*'
        ]
    },
    'user': {
        'description': 'Regular user',
        'permissions': [
            'contacts:*',
            'companies:*',
            'deals:own',
            'activities:*',
            'tasks:*',
            'reports:read'
        ]
    },
    'readonly': {
        'description': 'View-only access',
        'permissions': [
            'contacts:read',
            'companies:read',
            'deals:read',
            'activities:read',
            'tasks:read'
        ]
    }
}
```

### Middleware Implementation

```python
# middleware/auth.py
from fastapi import Request, HTTPException
from jose import jwt, JWTError

async def auth_middleware(request: Request, call_next):
    # Skip auth for public endpoints
    if request.url.path in ['/auth/login', '/auth/register', '/health']:
        return await call_next(request)
    
    # Get token from header or cookie
    token = request.cookies.get('access_token') or \
            request.headers.get('Authorization', '').replace('Bearer ', '')
    
    if not token:
        raise HTTPException(status_code=401, detail='Not authenticated')
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        request.state.user_id = payload['user_id']
        request.state.tenant_id = payload['tenant_id']
        request.state.role = payload['role']
        request.state.permissions = payload['permissions']
    except JWTError:
        raise HTTPException(status_code=401, detail='Invalid token')
    
    return await call_next(request)

# Dependency for route protection
def require_permission(resource: str, action: str):
    async def permission_checker(request: Request):
        user_permissions = request.state.permissions
        
        if '*' in user_permissions:
            return True
        
        required = f"{resource}:{action}"
        resource_all = f"{resource}:*"
        
        if required not in user_permissions and resource_all not in user_permissions:
            raise HTTPException(status_code=403, detail='Insufficient permissions')
        
        return True
    return permission_checker
```

---

## 8. Multi-Tenancy Implementation

### Tenant Resolution

```python
# middleware/tenant.py
from fastapi import Request, HTTPException

async def tenant_middleware(request: Request, call_next):
    # Skip for auth endpoints
    if request.url.path.startswith('/auth'):
        return await call_next(request)
    
    tenant_id = None
    
    # Method 1: Subdomain
    host = request.headers.get('host', '')
    subdomain = host.split('.')[0] if '.' in host else None
    if subdomain and subdomain != 'www':
        tenant = await get_tenant_by_subdomain(subdomain)
        tenant_id = tenant.id if tenant else None
    
    # Method 2: Custom domain
    if not tenant_id:
        tenant = await get_tenant_by_domain(host)
        tenant_id = tenant.id if tenant else None
    
    # Method 3: Header (for API clients)
    if not tenant_id:
        tenant_header = request.headers.get('X-Tenant-ID')
        if tenant_header:
            tenant_id = tenant_header
    
    # Method 4: From token (already validated)
    if not tenant_id and hasattr(request.state, 'tenant_id'):
        tenant_id = request.state.tenant_id
    
    if not tenant_id:
        raise HTTPException(status_code=400, detail='Tenant not found')
    
    # Verify tenant status
    tenant = await get_tenant(tenant_id)
    if not tenant or tenant.status != 'active':
        raise HTTPException(status_code=403, detail='Tenant is not active')
    
    request.state.tenant = tenant
    return await call_next(request)
```

### Row-Level Security

```python
# database/query.py
from sqlalchemy import select

def tenant_scoped_query(query, tenant_id, model):
    """
    Automatically add tenant_id filter to all queries
    """
    if hasattr(model, 'tenant_id'):
        return query.where(model.tenant_id == tenant_id)
    return query

# Usage in services
async def get_contacts(tenant_id: UUID, filters: dict):
    query = select(Contact)
    query = tenant_scoped_query(query, tenant_id, Contact)
    
    # Apply filters
    if filters.get('search'):
        query = query.where(
            (Contact.first_name.ilike(f"%{filters['search']}%")) |
            (Contact.last_name.ilike(f"%{filters['search']}%")) |
            (Contact.email.ilike(f"%{filters['search']}%"))
        )
    
    result = await db.execute(query)
    return result.scalars().all()
```

### Tenant Quotas

```python
TENANT_QUOTAS = {
    'free': {
        'users': 3,
        'contacts': 1000,
        'companies': 100,
        'deals': 500,
        'storage_mb': 100,
        'api_calls_per_day': 1000,
        'automation_rules': 5,
        'email_accounts': 1
    },
    'pro': {
        'users': 25,
        'contacts': 50000,
        'companies': 10000,
        'deals': 25000,
        'storage_mb': 5000,
        'api_calls_per_day': 50000,
        'automation_rules': 50,
        'email_accounts': 10
    },
    'enterprise': {
        'users': -1,  # Unlimited
        'contacts': -1,
        'companies': -1,
        'deals': -1,
        'storage_mb': 50000,
        'api_calls_per_day': -1,
        'automation_rules': -1,
        'email_accounts': -1
    }
}

async def check_quota(tenant_id: UUID, resource: str):
    tenant = await get_tenant(tenant_id)
    quota = TENANT_QUOTAS[tenant.subscription_tier][resource]
    
    if quota == -1:  # Unlimited
        return True
    
    current_count = await get_resource_count(tenant_id, resource)
    return current_count < quota
```

---

## 9. Automation Engine

### Automation Rule Structure

```python
# models/automation.py
from enum import Enum
from pydantic import BaseModel

class TriggerType(str, Enum):
    RECORD_CREATED = "record_created"
    RECORD_UPDATED = "record_updated"
    FIELD_CHANGED = "field_changed"
    DATE_REACHED = "date_reached"
    WEBHOOK = "webhook"

class ActionType(str, Enum):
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

class AutomationRule(BaseModel):
    id: UUID
    tenant_id: UUID
    name: str
    trigger_type: TriggerType
    trigger_entity: str  # contact, company, deal, activity
    trigger_conditions: list[Condition]
    actions: list[Action]
    is_active: bool
    execution_order: int

class Condition(BaseModel):
    field: str
    operator: str  # equals, not_equals, contains, greater_than, less_than, is_empty
    value: Any

class Action(BaseModel):
    action_type: ActionType
    config: dict
```

### Automation Executor

```python
# services/automation_service.py
from celery import task

class AutomationService:
    async def trigger_rule(self, entity_type: str, event: str, entity_id: UUID):
        """
        Check and execute matching automation rules
        """
        rules = await self.get_active_rules(entity_type, event)
        
        for rule in sorted(rules, key=lambda r: r.execution_order):
            if await self.check_conditions(rule, entity_id):
                await self.execute_actions(rule, entity_id)
    
    async def check_conditions(self, rule: AutomationRule, entity_id: UUID) -> bool:
        """
        Evaluate all conditions against the entity
        """
        entity = await self.get_entity(rule.trigger_entity, entity_id)
        
        for condition in rule.trigger_conditions:
            field_value = getattr(entity, condition.field)
            
            if not self.evaluate_condition(field_value, condition):
                return False
        
        return True
    
    def evaluate_condition(self, value: Any, condition: Condition) -> bool:
        operators = {
            'equals': lambda v, c: v == c.value,
            'not_equals': lambda v, c: v != c.value,
            'contains': lambda v, c: c.value in str(v),
            'greater_than': lambda v, c: v > c.value,
            'less_than': lambda v, c: v < c.value,
            'is_empty': lambda v, c: v is None or v == '',
            'is_not_empty': lambda v, c: v is not None and v != '',
        }
        return operators[condition.operator](value, condition)
    
    async def execute_actions(self, rule: AutomationRule, entity_id: UUID):
        """
        Execute all actions in the rule
        """
        for action in rule.actions:
            try:
                await self.execute_action(action, entity_id)
                await self.log_execution(rule.id, 'success', entity_id)
            except Exception as e:
                await self.log_execution(rule.id, 'failed', entity_id, str(e))
    
    async def execute_action(self, action: Action, entity_id: UUID):
        handlers = {
            ActionType.SEND_EMAIL: self.send_email_action,
            ActionType.CREATE_TASK: self.create_task_action,
            ActionType.UPDATE_FIELD: self.update_field_action,
            ActionType.CREATE_ACTIVITY: self.create_activity_action,
            ActionType.SEND_WEBHOOK: self.send_webhook_action,
            ActionType.ASSIGN_OWNER: self.assign_owner_action,
            ActionType.ADD_TAG: self.add_tag_action,
        }
        await handlers[action.action_type](action.config, entity_id)

# Celery task for async execution
@task(bind=True, max_retries=3)
def execute_automation_rule(self, rule_id: str, entity_type: str, entity_id: str):
    try:
        automation_service = AutomationService()
        asyncio.run(automation_service.trigger_rule(entity_type, 'created', UUID(entity_id)))
    except Exception as e:
        self.retry(exc=e, countdown=60)
```

### Example Automation Rules

```yaml
# Rule 1: Auto-assign leads based on company size
name: "Auto-assign enterprise leads"
trigger:
  type: record_created
  entity: contact
  conditions:
    - field: company_size
      operator: greater_than
      value: 100
actions:
  - type: assign_owner
    config:
      owner_id: "uuid-of-sales-manager"

# Rule 2: Send welcome email to new contacts
name: "Welcome email"
trigger:
  type: record_created
  entity: contact
  conditions:
    - field: lead_source
      operator: equals
      value: website
actions:
  - type: send_email
    config:
      template: welcome_email
      to: "{{ contact.email }}"
  - type: create_task
    config:
      subject: "Follow up with {{ contact.first_name }}"
      due_date: "+3 days"
      assigned_to: "{{ current_user.id }}"

# Rule 3: Notify on high-value deal creation
name: "High-value deal alert"
trigger:
  type: record_created
  entity: deal
  conditions:
    - field: value
      operator: greater_than
      value: 50000
actions:
  - type: send_email
    config:
      template: high_value_deal
      to: "sales-manager@company.com"
  - type: send_whatsapp
    config:
      to: "+1234567890"
      message: "New high-value deal: {{ deal.name }} - ${{ deal.value }}"

# Rule 4: Move stale deals back to prospecting
name: "Stale deal reminder"
trigger:
  type: date_reached
  entity: deal
  conditions:
    - field: stage_changed_at
      operator: older_than
      value: 30  # days
    - field: stage.is_won
      operator: equals
      value: false
actions:
  - type: create_task
    config:
      subject: "Review stale deal: {{ deal.name }}"
      priority: high
      assigned_to: "{{ deal.owner_id }}"
```

---

## 10. Admin Dashboard

### Super Admin Features

```
┌─────────────────────────────────────────────────────────────┐
│                    Super Admin Dashboard                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  PLATFORM OVERVIEW                                           │
│  ┌─────────────┬─────────────┬─────────────┬─────────────┐ │
│  │ Total       │ Active      │ Revenue     │ API Calls   │ │
│  │ Tenants     │ Tenants     │ (MTD)       │ (Today)     │ │
│  │ 1,234       │ 1,100       │ $45,678     │ 234,567     │ │
│  └─────────────┴─────────────┴─────────────┴─────────────┘ │
│                                                              │
│  TENANT MANAGEMENT                                           │
│  • List all tenants with filters                            │
│  • Create tenant manually                                   │
│  • Suspend/activate tenants                                 │
│  • Impersonate tenant user                                  │
│  • View tenant usage                                        │
│  • Modify tenant quotas                                     │
│  • Delete tenant (with data backup)                         │
│                                                              │
│  SYSTEM HEALTH                                               │
│  • Server metrics (CPU, Memory, Disk)                       │
│  • Database performance                                     │
│  • Queue status (Celery workers)                            │
│  • Error tracking & alerts                                  │
│  • Audit log viewer                                         │
│                                                              │
│  USER MANAGEMENT                                             │
│  • Platform-wide user search                                │
│  • Force password reset                                     │
│  • View user activity                                       │
│  • Ban users                                                │
│                                                              │
│  CONFIGURATION                                               │
│  • Global settings                                          │
│  • Feature flags                                            │
│  • Email templates                                          │
│  • System announcements                                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Tenant Admin Features

```
┌─────────────────────────────────────────────────────────────┐
│                    Tenant Admin Dashboard                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  TENANT SETTINGS                                             │
│  • Company information                                      │
│  • Branding (logo, colors, favicon)                         │
│  • Custom domain configuration                              │
│  • Business hours & timezone                                │
│  • Currency & date format                                   │
│                                                              │
│  USER MANAGEMENT                                             │
│  • Add/remove users                                         │
│  • Assign roles                                             │
│  • Reset passwords                                          │
│  • View user activity                                       │
│  • Transfer ownership                                       │
│  • Deactivate users                                         │
│                                                              │
│  ROLES & PERMISSIONS                                         │
│  • Create custom roles                                      │
│  • Define permissions per role                              │
│  • Clone existing roles                                     │
│                                                              │
│  DATA MANAGEMENT                                             │
│  • Import data (CSV, Excel)                                 │
│  • Export all data                                          │
│  • Data cleanup tools                                       │
│  • Duplicate merging                                        │
│                                                              │
│  INTEGRATIONS                                                │
│  • Email accounts                                           │
│  • Calendar sync                                            │
│  • Phone integration                                        │
│  • API key management                                       │
│  • Webhook configuration                                    │
│                                                              │
│  BILLING & SUBSCRIPTION                                      │
│  • Current plan details                                     │
│  • Usage statistics                                         │
│  • Upgrade/downgrade                                        │
│  • Payment history                                          │
│  • Invoice download                                         │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 11. User Management

### User Roles & Permissions Matrix

```
┌────────────────────┬──────────┬─────────────┬──────────┬──────────┬──────────┐
│ Permission         │ Super    │ Tenant      │ Manager  │ User     │ Readonly │
│                    │ Admin    │ Admin       │          │          │          │
├────────────────────┼──────────┼─────────────┼──────────┼──────────┼──────────┤
│ View Dashboard     │    ✓     │      ✓      │    ✓     │    ✓     │    ✓     │
│ View Contacts      │    ✓     │      ✓      │    ✓     │    ✓     │    ✓     │
│ Create Contacts    │    ✓     │      ✓      │    ✓     │    ✓     │    ✗     │
│ Edit Contacts      │    ✓     │      ✓      │    ✓     │    ✓     │    ✗     │
│ Delete Contacts    │    ✓     │      ✓      │    ✓     │  Own     │    ✗     │
│ Export Contacts    │    ✓     │      ✓      │    ✓     │    ✗     │    ✗     │
│ View Companies     │    ✓     │      ✓      │    ✓     │    ✓     │    ✓     │
│ Create Companies   │    ✓     │      ✓      │    ✓     │    ✓     │    ✗     │
│ View Deals         │    ✓     │      ✓      │    ✓     │    ✓     │    ✓     │
│ Create Deals       │    ✓     │      ✓      │    ✓     │  Own     │    ✗     │
│ Edit Deals         │    ✓     │      ✓      │    ✓     │  Own     │    ✗     │
│ Move Deal Stage    │    ✓     │      ✓      │    ✓     │  Own     │    ✗     │
│ Mark Deal Won/Lost │    ✓     │      ✓      │    ✓     │  Own     │    ✗     │
│ View Activities    │    ✓     │      ✓      │    ✓     │    ✓     │    ✓     │
│ Create Activities  │    ✓     │      ✓      │    ✓     │    ✓     │    ✗     │
│ View Tasks         │    ✓     │      ✓      │    ✓     │    ✓     │    ✓     │
│ Create Tasks       │    ✓     │      ✓      │    ✓     │    ✓     │    ✗     │
│ Assign Tasks       │    ✓     │      ✓      │    ✓     │    ✗     │    ✗     │
│ View Reports       │    ✓     │      ✓      │    ✓     │  Basic   │  Basic   │
│ Export Reports     │    ✓     │      ✓      │    ✓     │    ✗     │    ✗     │
│ Manage Users       │    ✓     │      ✓      │  View    │    ✗     │    ✗     │
│ Manage Roles       │    ✓     │      ✓      │    ✗     │    ✗     │    ✗     │
│ Manage Automation  │    ✓     │      ✓      │    ✓     │    ✗     │    ✗     │
│ Manage Settings    │    ✓     │      ✓      │    ✗     │    ✗     │    ✗     │
│ View Audit Logs    │    ✓     │      ✓      │    ✗     │    ✗     │    ✗     │
│ API Access         │    ✓     │      ✓      │    ✓     │    ✓     │    ✗     │
│ Webhooks           │    ✓     │      ✓      │    ✗     │    ✗     │    ✗     │
└────────────────────┴──────────┴─────────────┴──────────┴──────────┴──────────┘
```

### User Profile Features

```
┌─────────────────────────────────────────────────────────────┐
│                      User Profile                            │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  PERSONAL INFORMATION                                        │
│  • Avatar upload                                            │
│  • Name, email, phone                                       │
│  • Job title, department                                    │
│  • Timezone, language                                       │
│                                                              │
│  SECURITY                                                    │
│  • Change password                                          │
│  • Two-factor authentication                                │
│  • Active sessions                                          │
│  • Login history                                            │
│                                                              │
│  PREFERENCES                                                 │
│  • Dashboard layout                                         │
│  • Default views                                            │
│  • Email notifications                                      │
│  • Task reminders                                           │
│  • Date/time format                                         │
│  • Theme (light/dark)                                       │
│                                                              │
│  INTEGRATIONS                                                │
│  • Connected email accounts                                 │
│  • Calendar sync                                            │
│  • Signature settings                                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 12. Settings & Configuration

### Settings Categories

```python
SETTINGS_CATEGORIES = {
    'general': {
        'company_name': {'type': 'text', 'default': ''},
        'company_address': {'type': 'text', 'default': ''},
        'phone': {'type': 'phone', 'default': ''},
        'email': {'type': 'email', 'default': ''},
        'website': {'type': 'url', 'default': ''},
        'timezone': {'type': 'select', 'options': timezones, 'default': 'UTC'},
        'date_format': {'type': 'select', 'options': ['MM/DD/YYYY', 'DD/MM/YYYY', 'YYYY-MM-DD'], 'default': 'MM/DD/YYYY'},
        'time_format': {'type': 'select', 'options': ['12h', '24h'], 'default': '12h'},
        'currency': {'type': 'select', 'options': currencies, 'default': 'USD'},
        'language': {'type': 'select', 'options': languages, 'default': 'en'},
    },
    'sales': {
        'default_pipeline_id': {'type': 'reference', 'entity': 'pipeline'},
        'auto_assign_leads': {'type': 'boolean', 'default': False},
        'lead_round_robin': {'type': 'boolean', 'default': False},
        'deal_probability_default': {'type': 'number', 'default': 50},
        'stale_deal_threshold_days': {'type': 'number', 'default': 30},
    },
    'contacts': {
        'contact_duplicate_check': {'type': 'boolean', 'default': True},
        'contact_duplicate_fields': {'type': 'multiselect', 'options': ['email', 'phone', 'name'], 'default': ['email']},
        'required_contact_fields': {'type': 'multiselect', 'options': ['email', 'phone', 'name']},
        'contact_auto_scoring': {'type': 'boolean', 'default': False},
    },
    'email': {
        'signature': {'type': 'richtext', 'default': ''},
        'email_tracking': {'type': 'boolean', 'default': True},
        'email_templates': {'type': 'json', 'default': []},
        'default_email_account': {'type': 'reference', 'entity': 'email_account'},
    },
    'notifications': {
        'email_notifications': {'type': 'boolean', 'default': True},
        'task_reminders': {'type': 'boolean', 'default': True},
        'deal_stage_change': {'type': 'boolean', 'default': True},
        'new_lead_assignment': {'type': 'boolean', 'default': True},
        'daily_digest': {'type': 'boolean', 'default': True},
    },
    'security': {
        'password_min_length': {'type': 'number', 'default': 8},
        'password_require_special': {'type': 'boolean', 'default': True},
        'password_require_number': {'type': 'boolean', 'default': True},
        'session_timeout_minutes': {'type': 'number', 'default': 60},
        'max_login_attempts': {'type': 'number', 'default': 5},
        'ip_whitelist': {'type': 'json', 'default': []},
    },
    'branding': {
        'logo_url': {'type': 'image', 'default': ''},
        'favicon_url': {'type': 'image', 'default': ''},
        'primary_color': {'type': 'color', 'default': '#3B82F6'},
        'secondary_color': {'type': 'color', 'default': '#1E40AF'},
        'login_background': {'type': 'image', 'default': ''},
    },
}
```

### Settings UI

```html
<!-- settings/page.html -->
<div x-data="{ activeTab: 'general' }" class="flex">
    <!-- Sidebar -->
    <div class="w-64 bg-white border-r">
        <nav class="p-4">
            <a @click="activeTab = 'general'" 
               :class="activeTab === 'general' ? 'bg-blue-50 text-blue-600' : ''"
               class="block px-4 py-2 rounded cursor-pointer">
                General
            </a>
            <a @click="activeTab = 'sales'"
               :class="activeTab === 'sales' ? 'bg-blue-50 text-blue-600' : ''"
               class="block px-4 py-2 rounded cursor-pointer">
                Sales
            </a>
            <a @click="activeTab = 'contacts'"
               :class="activeTab === 'contacts' ? 'bg-blue-50 text-blue-600' : ''"
               class="block px-4 py-2 rounded cursor-pointer">
                Contacts
            </a>
            <!-- More tabs... -->
        </nav>
    </div>
    
    <!-- Content -->
    <div class="flex-1 p-8">
        <form hx-post="/api/settings"
              hx-swap="outerHTML"
              class="max-w-2xl">
            
            <div x-show="activeTab === 'general'">
                <h2 class="text-xl font-bold mb-4">General Settings</h2>
                
                <div class="space-y-4">
                    <div>
                        <label class="block text-sm font-medium">Company Name</label>
                        <input type="text" name="company_name" 
                               value="{{ settings.company_name }}"
                               class="mt-1 block w-full rounded-md border-gray-300 shadow-sm">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium">Timezone</label>
                        <select name="timezone" 
                                class="mt-1 block w-full rounded-md border-gray-300 shadow-sm">
                            {% for tz in timezones %}
                            <option value="{{ tz }}" 
                                    {% if settings.timezone == tz %}selected{% endif %}>
                                {{ tz }}
                            </option>
                            {% endfor %}
                        </select>
                    </div>
                    
                    <!-- More fields... -->
                </div>
            </div>
            
            <div x-show="activeTab === 'sales'">
                <h2 class="text-xl font-bold mb-4">Sales Settings</h2>
                <!-- Sales settings fields... -->
            </div>
            
            <div class="mt-6">
                <button type="submit" 
                        class="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
                    Save Settings
                </button>
            </div>
        </form>
    </div>
</div>
```

---

## 13. Data Input/Output

### Import System

```python
# services/import_service.py
import pandas as pd
from typing import Optional

class ImportService:
    SUPPORTED_FORMATS = ['csv', 'xlsx', 'xls', 'vcf']
    
    async def import_contacts(self, file: UploadFile, tenant_id: UUID, user_id: UUID) -> ImportResult:
        # Validate file
        if not self.validate_format(file.filename):
            raise ValueError(f"Unsupported format. Supported: {self.SUPPORTED_FORMATS}")
        
        # Parse file
        df = await self.parse_file(file)
        
        # Validate columns
        mapping = await self.auto_map_columns(df.columns)
        
        # Preview data
        preview = df.head(10).to_dict('records')
        
        # Process import
        results = {
            'total': len(df),
            'success': 0,
            'failed': 0,
            'duplicates': 0,
            'errors': []
        }
        
        for index, row in df.iterrows():
            try:
                # Check duplicates
                if await self.is_duplicate(row, tenant_id):
                    results['duplicates'] += 1
                    continue
                
                # Create contact
                contact = await self.create_contact(row, tenant_id, user_id)
                results['success'] += 1
                
            except Exception as e:
                results['failed'] += 1
                results['errors'].append({
                    'row': index + 1,
                    'error': str(e)
                })
        
        return results
    
    async def parse_file(self, file: UploadFile) -> pd.DataFrame:
        if file.filename.endswith('.csv'):
            return pd.read_csv(file.file)
        elif file.filename.endswith(('.xlsx', '.xls')):
            return pd.read_excel(file.file)
        elif file.filename.endswith('.vcf'):
            return await self.parse_vcard(file)
    
    async def auto_map_columns(self, columns: list) -> dict:
        """
        Auto-detect column mappings based on common names
        """
        mappings = {
            'first_name': ['first name', 'firstname', 'first', 'fname'],
            'last_name': ['last name', 'lastname', 'last', 'lname'],
            'email': ['email', 'e-mail', 'mail'],
            'phone': ['phone', 'telephone', 'mobile', 'cell'],
            'company': ['company', 'organization', 'business'],
            'title': ['title', 'position', 'role', 'job title'],
        }
        
        result = {}
        for field, possible_names in mappings.items():
            for col in columns:
                if col.lower() in possible_names:
                    result[field] = col
                    break
        
        return result
```

### Export System

```python
# services/export_service.py
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
import csv
import io

class ExportService:
    FORMATS = ['csv', 'xlsx', 'pdf', 'json']
    
    async def export_contacts(self, tenant_id: UUID, format: str, filters: dict) -> bytes:
        contacts = await self.get_contacts(tenant_id, filters)
        
        if format == 'csv':
            return self.export_csv(contacts)
        elif format == 'xlsx':
            return self.export_excel(contacts)
        elif format == 'pdf':
            return self.export_pdf(contacts)
        elif format == 'json':
            return self.export_json(contacts)
    
    def export_csv(self, data: list) -> bytes:
        output = io.BytesIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['First Name', 'Last Name', 'Email', 'Phone', 'Company', 'Created At'])
        
        # Data
        for contact in data:
            writer.writerow([
                contact.first_name,
                contact.last_name,
                contact.email,
                contact.phone,
                contact.company.name if contact.company else '',
                contact.created_at.isoformat()
            ])
        
        return output.getvalue()
    
    def export_excel(self, data: list) -> bytes:
        output = io.BytesIO()
        
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df = pd.DataFrame([{
                'First Name': c.first_name,
                'Last Name': c.last_name,
                'Email': c.email,
                'Phone': c.phone,
                'Company': c.company.name if c.company else '',
                'Created At': c.created_at
            } for c in data])
            
            df.to_excel(writer, sheet_name='Contacts', index=False)
            
            # Format
            workbook = writer.book
            worksheet = writer.sheets['Contacts']
            header_format = workbook.add_format({'bold': True, 'bg_color': '#4F46E5', 'font_color': 'white'})
            
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)
        
        return output.getvalue()
    
    def export_pdf(self, data: list) -> bytes:
        output = io.BytesIO()
        doc = SimpleDocTemplate(output, pagesize=letter)
        
        # Table data
        table_data = [['First Name', 'Last Name', 'Email', 'Phone', 'Company']]
        for contact in data:
            table_data.append([
                contact.first_name,
                contact.last_name,
                contact.email,
                contact.phone,
                contact.company.name if contact.company else ''
            ])
        
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), '#4F46E5'),
            ('TEXTCOLOR', (0, 0), (-1, 0), '#ffffff'),
            ('GRID', (0, 0), (-1, -1), 0.5, '#cccccc'),
            ('VALIGN', (0, 0), (-1, -1), 'middle'),
            ('ALIGN', (0, 0), (-1, -1), 'left'),
        ]))
        
        doc.build([table])
        return output.getvalue()
```

---

## 14. Security Measures

### Security Checklist

```
┌─────────────────────────────────────────────────────────────┐
│                     Security Measures                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  AUTHENTICATION                                              │
│  ✓ Password hashing (bcrypt, 12 rounds)                     │
│  ✓ JWT tokens with short expiry                             │
│  ✓ Refresh token rotation                                   │
│  ✓ HTTP-only cookies                                        │
│  ✓ CSRF protection                                          │
│  ✓ Rate limiting on auth endpoints                          │
│  ✓ Account lockout after failed attempts                    │
│  ✓ Two-factor authentication (TOTP)                         │
│                                                              │
│  AUTHORIZATION                                               │
│  ✓ Role-based access control                                │
│  ✓ Row-level security (tenant isolation)                    │
│  ✓ Resource ownership validation                            │
│  ✓ Permission checks on every endpoint                      │
│                                                              │
│  DATA PROTECTION                                             │
│  ✓ HTTPS everywhere                                         │
│  ✓ Database encryption at rest                              │
│  ✓ Sensitive data encryption (PII)                          │
│  ✓ Secure file upload validation                            │
│  ✓ SQL injection prevention (parameterized queries)         │
│  ✓ XSS prevention (output encoding)                         │
│                                                              │
│  API SECURITY                                                │
│  ✓ API key authentication                                   │
│  ✓ Rate limiting per API key                                │
│  ✓ Request validation                                       │
│  ✓ Response size limits                                     │
│  ✓ CORS configuration                                       │
│                                                              │
│  MONITORING                                                  │
│  ✓ Audit logging (all actions)                              │
│  ✓ Login attempt logging                                    │
│  ✓ Suspicious activity detection                            │
│  ✓ Security alerts                                          │
│  ✓ Failed request monitoring                                │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Rate Limiting

```python
# middleware/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Usage in routes
@app.post("/auth/login")
@limiter.limit("5/minute")
async def login(request: Request, credentials: LoginSchema):
    ...

@app.post("/api/contacts")
@limiter.limit("100/minute")
async def create_contact(request: Request, contact: ContactSchema):
    ...

# Tenant-based rate limiting
async def tenant_rate_limit(request: Request):
    tenant_id = request.state.tenant_id
    return f"tenant:{tenant_id}"

limiter = Limiter(key_func=tenant_rate_limit)
```

---

## 15. Testing Strategy

### Test Structure

```
tests/
├── conftest.py              # Pytest fixtures
├── factories/               # Test data factories
│   ├── tenant_factory.py
│   ├── user_factory.py
│   ├── contact_factory.py
│   └── ...
├── unit/
│   ├── test_models/
│   ├── test_services/
│   ├── test_utils/
│   └── test_schemas/
├── integration/
│   ├── test_api/
│   │   ├── test_auth.py
│   │   ├── test_contacts.py
│   │   ├── test_deals.py
│   │   └── ...
│   ├── test_automation/
│   └── test_integrations/
├── e2e/
│   ├── test_user_flows.py
│   └── test_multi_tenancy.py
└── load/
    └── test_performance.py
```

### Test Examples

```python
# tests/integration/test_api/test_contacts.py
import pytest
from fastapi.testclient import TestClient

@pytest.mark.asyncio
async def test_create_contact(client: TestClient, auth_headers, tenant):
    """Test creating a new contact"""
    payload = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "phone": "+1234567890"
    }
    
    response = client.post("/api/contacts", json=payload, headers=auth_headers)
    
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == "John"
    assert data["email"] == "john@example.com"
    assert "id" in data

@pytest.mark.asyncio
async def test_contact_tenant_isolation(client: TestClient, tenant_a, tenant_b, user_a):
    """Test that users can only see contacts from their tenant"""
    # Create contact in tenant B
    contact_b = await create_contact(tenant_id=tenant_b.id, email="test@example.com")
    
    # User from tenant A tries to access
    response = client.get(
        f"/api/contacts/{contact_b.id}",
        headers=get_auth_headers(user_a)
    )
    
    assert response.status_code == 404  # Not found (not 403 to prevent enumeration)

@pytest.mark.asyncio
async def test_automation_trigger_on_contact_create(client, tenant, auth_headers):
    """Test automation rule triggers when contact is created"""
    # Create automation rule
    rule = await create_automation_rule(
        tenant_id=tenant.id,
        trigger_type="record_created",
        trigger_entity="contact",
        conditions=[{"field": "lead_source", "operator": "equals", "value": "website"}],
        actions=[{"action_type": "send_email", "config": {"template": "welcome"}}]
    )
    
    # Create matching contact
    response = client.post("/api/contacts", json={
        "first_name": "Test",
        "last_name": "User",
        "email": "test@example.com",
        "lead_source": "website"
    }, headers=auth_headers)
    
    # Wait for automation
    await asyncio.sleep(1)
    
    # Check automation log
    log = await get_automation_log(rule.id)
    assert log.execution_status == "success"
```

---

## 16. Deployment Plan

### Docker Compose Setup

```yaml
# docker-compose.yml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: nucrm
      POSTGRES_USER: nucrm
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U nucrm"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis Cache & Queue
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # FastAPI Application
  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      DATABASE_URL: postgresql://nucrm:${DB_PASSWORD}@postgres/nucrm
      REDIS_URL: redis://redis
      SECRET_KEY: ${SECRET_KEY}
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - ./backend:/app
    ports:
      - "8000:8000"
    command: uvicorn app.main:app --host 0.0.0.0 --reload

  # Celery Worker
  celery_worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      DATABASE_URL: postgresql://nucrm:${DB_PASSWORD}@postgres/nucrm
      REDIS_URL: redis://redis
    depends_on:
      - redis
      - postgres
    volumes:
      - ./backend:/app
    command: celery -A celery_worker worker --loglevel=info

  # Celery Beat (Scheduled Tasks)
  celery_beat:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      DATABASE_URL: postgresql://nucrm:${DB_PASSWORD}@postgres/nucrm
      REDIS_URL: redis://redis
    depends_on:
      - redis
    volumes:
      - ./backend:/app
    command: celery -A celery_worker beat --loglevel=info

  # Nginx Reverse Proxy
  nginx:
    image: nginx:alpine
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
      - ./frontend/static:/var/www/static
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - api

volumes:
  postgres_data:
  redis_data:
```

### Production Deployment

```yaml
# Kubernetes deployment (for scaling)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nucrm-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nucrm-api
  template:
    metadata:
      labels:
        app: nucrm-api
    spec:
      containers:
      - name: api
        image: nucrm/api:latest
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: nucrm-secrets
              key: database-url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: nucrm-api
spec:
  selector:
    app: nucrm-api
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
```

---

## 17. Development Phases

### Phase 1: Foundation (Weeks 1-2)

```
┌─────────────────────────────────────────────────────────────┐
│ Phase 1: Core Foundation                                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  WEEK 1                                                      │
│  □ Project setup (FastAPI, SQLAlchemy, Alembic)             │
│  □ Database schema design & migrations                      │
│  □ Tenant model & multi-tenancy middleware                  │
│  □ User authentication (register, login, JWT)               │
│  □ Basic user management                                    │
│                                                              │
│  WEEK 2                                                      │
│  □ Contact CRUD operations                                  │
│  □ Contact list view with pagination                        │
│  □ Contact search & filtering                               │
│  □ Basic HTMX frontend setup                                │
│  □ Tailwind CSS styling                                     │
│  □ Dashboard skeleton                                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Phase 2: Core CRM (Weeks 3-4)

```
┌─────────────────────────────────────────────────────────────┐
│ Phase 2: Core CRM Features                                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  WEEK 3                                                      │
│  □ Company management                                       │
│  □ Contact-Company relationships                            │
│  □ Pipeline & stages                                        │
│  □ Deal management                                          │
│  □ Kanban board (HTMX + Alpine)                             │
│                                                              │
│  WEEK 4                                                      │
│  □ Activity tracking (calls, meetings, notes)               │
│  □ Task management                                          │
│  □ Activity timeline                                        │
│  □ Basic reporting                                          │
│  □ Import/Export (CSV)                                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Phase 3: Advanced Features (Weeks 5-6)

```
┌─────────────────────────────────────────────────────────────┐
│ Phase 3: Advanced Features                                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  WEEK 5                                                      │
│  □ Automation engine (triggers & actions)                   │
│  □ Automation rule builder UI                               │
│  □ Email integration (IMAP/SMTP)                            │
│  □ Email sending & tracking                                 │
│                                                              │
│  WEEK 6                                                      │
│  □ Roles & permissions system                               │
│  □ Custom fields                                            │
│  □ Settings management                                      │
│  □ Audit logging                                            │
│  □ Webhooks                                                 │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Phase 4: Polish & Testing (Weeks 7-8)

```
┌─────────────────────────────────────────────────────────────┐
│ Phase 4: Polish & Testing                                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  WEEK 7                                                      │
│  □ Admin dashboard (super admin)                            │
│  □ Tenant admin panel                                       │
│  □ Usage tracking & quotas                                  │
│  □ Performance optimization                                 │
│  □ Security hardening                                       │
│                                                              │
│  WEEK 8                                                      │
│  □ Comprehensive testing                                    │
│  □ Load testing                                             │
│  □ Bug fixes                                                │
│  □ Documentation                                            │
│  □ Deployment setup                                         │
│  □ Production readiness                                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Quick Start Commands

```bash
# 1. Create project structure
mkdir -p nucrm/{backend,frontend,celery_worker}
cd nucrm

# 2. Initialize backend
cd backend
python -m venv venv
source venv/bin/activate
pip install fastapi uvicorn sqlalchemy alembic pydantic python-jose passlib

# 3. Initialize database
alembic init alembic
# Configure alembic.ini

# 4. Create FastAPI app
# Create app/main.py, app/models/, app/schemas/, app/api/

# 5. Run development server
uvicorn app.main:app --reload

# 6. Frontend setup
cd ../frontend
# Add HTMX, Alpine.js, Tailwind CSS

# 7. Docker setup
# Create docker-compose.yml
docker-compose up -d
```

---

## Success Metrics

```
┌─────────────────────────────────────────────────────────────┐
│                     Success Metrics                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  PERFORMANCE                                                 │
│  • API response time < 100ms (p95)                          │
│  • Page load time < 2s                                      │
│  • 99.9% uptime                                             │
│  • Support 1000+ concurrent users                           │
│                                                              │
│  RELIABILITY                                                 │
│  • Zero data loss                                           │
│  • Automated backups (hourly)                               │
│  • Recovery time < 1 hour                                   │
│  • Error rate < 0.1%                                        │
│                                                              │
│  SECURITY                                                    │
│  • No critical vulnerabilities                              │
│  • All data encrypted                                       │
│  • SOC 2 compliance ready                                   │
│  • Regular security audits                                  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Next Steps

1. **Review this plan** and confirm tech stack choices
2. **Start Phase 1** - Project setup and foundation
3. **Iterate** - Build, test, refine each phase
4. **Deploy** - Get to production quickly with MVP
5. **Scale** - Add features based on user feedback

---

**Ready to start building nucrm?** Let me know if you want me to begin with Phase 1 implementation!
