# 🚀 nucrm

> ### A Product of abetworks.in

[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-blue)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://python.org)
[![HTMX](https://img.shields.io/badge/HTMX-1.9.10-green)](https://htmx.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

**nucrm** is a robust, multi-tenant Customer Relationship Management (CRM) system built with industry best practices by **abetworks.in**. Features include contact management, deal pipelines, automation engine, email integration, and comprehensive reporting.

---

## 🏢 About abetworks.in

**abetworks.in** is a technology company specializing in enterprise-grade software solutions. nucrm represents our commitment to delivering high-quality, scalable, and secure business applications.

- **Product Website**: https://abetworks.in/nucrm
- **Corporate Website**: https://abetworks.in
- **Email**: info@abetworks.in
- **Support**: support@abetworks.in
- **Sales**: sales@abetworks.in

---

## ⚠️ Official Product Notice

> **nucrm is a proprietary product of abetworks.in**
> 
> Copyright © 2024 abetworks.in. All rights reserved.
> 
> This software and associated documentation files are the exclusive property of abetworks.in. Unauthorized copying, distribution, or use of this software is strictly prohibited.

---

## ✨ Features

### Core CRM
- 📇 **Contact Management** - Full CRUD with import/export, duplicate detection, custom fields
- 🏢 **Company Management** - Hierarchical organization structure
- 💰 **Deal Pipelines** - Visual Kanban board with customizable stages
- 📅 **Activity Tracking** - Calls, emails, meetings, tasks, notes
- ✅ **Task Management** - Assign, track, and complete tasks with reminders

### Advanced Features
- 🤖 **Automation Engine** - Rule-based triggers and actions
- 📧 **Email Integration** - IMAP/SMTP, Gmail, Outlook support
- 📊 **Reports & Analytics** - Dashboard, sales forecasts, conversion rates
- 🔐 **Multi-Tenancy** - Complete data isolation per tenant
- 👥 **User Management** - RBAC with custom roles and permissions
- 🔗 **API & Webhooks** - RESTful API, API keys, outgoing webhooks
- 📝 **Audit Logging** - Complete activity trail for compliance

### Technical Highlights
- ⚡ **FastAPI** - High-performance async Python backend
- 🎨 **HTMX + Alpine.js** - Lightweight, reactive frontend (no build step)
- 🗄️ **PostgreSQL** - Robust relational database
- 📦 **Celery** - Background task processing
- 🔒 **Security** - JWT auth, password hashing, rate limiting
- 🐳 **Docker** - Containerized deployment ready

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Option 1: Docker Compose (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/nucrm.git
cd nucrm

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up -d

# Access application
open http://localhost:8000
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Set up database
createdb nucrm

# Copy and configure environment
cp .env.example .env
# Edit .env with your database credentials

# Run database migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload

# Start Celery worker (separate terminal)
celery -A celery_worker worker --loglevel=info

# Start Celery beat (separate terminal)
celery -A celery_worker beat --loglevel=info
```

## 📁 Project Structure

```
nucrm/
├── backend/
│   ├── app/
│   │   ├── api/              # API routes
│   │   │   ├── auth.py
│   │   │   ├── contacts.py
│   │   │   ├── companies.py
│   │   │   ├── deals.py
│   │   │   └── ...
│   │   ├── models/           # SQLAlchemy models
│   │   │   ├── tenant.py
│   │   │   ├── user.py
│   │   │   ├── contact.py
│   │   │   └── ...
│   │   ├── schemas/          # Pydantic schemas
│   │   │   ├── auth.py
│   │   │   ├── contact.py
│   │   │   └── ...
│   │   ├── services/         # Business logic
│   │   ├── middleware/       # Auth, tenant, rate limit
│   │   ├── utils/            # Security, helpers
│   │   ├── config.py         # Settings
│   │   ├── database.py       # DB connection
│   │   └── main.py           # FastAPI app
│   └── requirements.txt
├── frontend/
│   ├── templates/
│   │   ├── base.html
│   │   ├── pages/
│   │   │   ├── dashboard.html
│   │   │   ├── contacts.html
│   │   │   └── login.html
│   │   └── partials/
│   └── static/
├── celery_worker/
│   ├── celery_config.py
│   └── tasks.py
├── docker-compose.yml
└── README.md
```

## 📚 API Documentation

Once running, access interactive API docs:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Example API Calls

```bash
# Register new tenant
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_name": "Acme Corp",
    "tenant_slug": "acme-corp",
    "email": "admin@acme.com",
    "password": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe"
  }'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@acme.com",
    "password": "SecurePass123!"
  }'

# Create contact
curl -X POST http://localhost:8000/api/contacts \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane@example.com",
    "phone": "+1234567890"
  }'
```

## 🔐 Security

- **Password Hashing**: bcrypt with 12 rounds
- **JWT Tokens**: 15-minute access, 7-day refresh
- **Rate Limiting**: 100 requests/minute (configurable)
- **CORS**: Configurable allowed origins
- **Audit Logging**: All write operations logged
- **Multi-Tenancy**: Row-level security with tenant isolation

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api/test_contacts.py
```

## 📊 Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## 🌍 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_ENV` | Environment (development/production) | `development` |
| `SECRET_KEY` | JWT signing key (min 32 chars) | *required* |
| `DATABASE_URL` | PostgreSQL connection string | *required* |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `SMTP_HOST` | Email server host | `smtp.gmail.com` |
| `SMTP_USER` | Email username | - |
| `SMTP_PASSWORD` | Email password | - |

See `.env.example` for all options.

## 🚢 Deployment

### Production Checklist

- [ ] Change `SECRET_KEY` to strong random value
- [ ] Set `APP_ENV=production`
- [ ] Configure HTTPS/SSL
- [ ] Set up database backups
- [ ] Configure monitoring (Prometheus, Grafana)
- [ ] Set up log aggregation (ELK, Splunk)
- [ ] Configure CDN for static assets
- [ ] Enable database connection pooling
- [ ] Set up Redis persistence
- [ ] Configure Celery worker scaling

### Kubernetes

```yaml
# See k8s/ directory for manifests
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com) - Modern Python web framework
- [HTMX](https://htmx.org) - Hypermedia-driven frontend
- [Alpine.js](https://alpinejs.dev) - Lightweight JavaScript framework
- [Tailwind CSS](https://tailwindcss.com) - Utility-first CSS framework
- [SQLAlchemy](https://sqlalchemy.org) - Python SQL toolkit

## 📞 Support & Contact

- **Product Website**: https://abetworks.in/nucrm
- **Corporate Website**: https://abetworks.in
- **Documentation**: https://docs.abetworks.in/nucrm
- **Support Email**: support@abetworks.in
- **Sales Email**: sales@abetworks.in
- **General Inquiry**: info@abetworks.in
- **GitHub Issues**: https://github.com/abetworks/nucrm/issues

---

## 🏢 About abetworks.in

**abetworks.in** is a leading technology company specializing in enterprise-grade software solutions, cloud services, and digital transformation. Our products empower businesses worldwide with cutting-edge technology.

### Our Products

- **nucrm** - Enterprise Multi-Tenant CRM
- More products coming soon...

### Follow abetworks.in

- **LinkedIn**: https://linkedin.com/company/abetworks
- **Twitter**: https://twitter.com/abetworks_in
- **GitHub**: https://github.com/abetworks

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

**Copyright © 2024 abetworks.in. All rights reserved.**

---

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com) - Modern Python web framework
- [HTMX](https://htmx.org) - Hypermedia-driven frontend
- [Alpine.js](https://alpinejs.dev) - Lightweight JavaScript framework
- [Tailwind CSS](https://tailwindcss.com) - Utility-first CSS framework
- [SQLAlchemy](https://sqlalchemy.org) - Python SQL toolkit

---

**nucrm** - A Product of abetworks.in

Built with ❤️ by abetworks.in using FastAPI and HTMX

**Copyright © 2024 abetworks.in. All rights reserved.**
