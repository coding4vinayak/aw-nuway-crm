# 🚀 nucrm - Production Deployment Guide

> ### A Product of abetworks.in

---

## 🏢 abetworks.in Product Information

**nucrm** is a proprietary enterprise CRM solution developed by **abetworks.in**.

- **Product**: nucrm - Enterprise Multi-Tenant CRM
- **Vendor**: abetworks.in
- **Website**: https://abetworks.in/nucrm
- **Support**: support@abetworks.in
- **Documentation**: https://docs.abetworks.in/nucrm

---

## ⚠️ Copyright Notice

> Copyright © 2024 abetworks.in. All rights reserved.
> 
> nucrm is a registered trademark of abetworks.in.
> This software and documentation are the exclusive property of abetworks.in.
> Unauthorized copying, distribution, or use is strictly prohibited.

---

## ✅ Deployment Status: READY

All services are now running in a unified, production-ready configuration by abetworks.in:

| Service | Status | Description |
|---------|--------|-------------|
| **API + Frontend** | ✅ Running | FastAPI with HTMX frontend |
| **Celery Worker** | ✅ Running | Background task processing |
| **Celery Beat** | ✅ Running | Scheduled tasks |
| **Nginx** | ✅ Running | Reverse proxy |
| **PostgreSQL** | ✅ Running | Database |
| **Redis** | ✅ Running | Cache & message broker |

## 📦 Quick Start

### Start All Services

```bash
cd nucrm
docker-compose up -d
```

### Check Status

```bash
docker-compose ps
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f nginx
```

### Stop All Services

```bash
docker-compose down
```

## 🌐 Access Points

| Service | URL | Description |
|---------|-----|-------------|
| **Main Site** | http://localhost | Nginx proxy (port 80) |
| **API Direct** | http://localhost:8000 | Direct API access |
| **API Docs** | http://localhost/docs | Swagger UI |
| **ReDoc** | http://localhost/redoc | Alternative docs |
| **Database** | localhost:5432 | PostgreSQL |
| **Redis** | localhost:6379 | Redis cache |

## 🔧 Configuration

### Environment Variables

Create `.env` file:

```bash
# Security
SECRET_KEY=your-super-secret-key-min-32-characters-long

# Environment
APP_ENV=production  # development, staging, production

# Database
DATABASE_URL=postgresql://nucrm:nucrm_password@postgres/nucrm

# Redis
REDIS_URL=redis://redis

# Celery
CELERY_BROKER_URL=redis://redis
```

### Nginx Configuration

Edit `nginx/nginx.conf` for:
- SSL certificates
- Custom domains
- Rate limiting
- Gzip compression

## 📊 Architecture

```
                    ┌─────────────┐
                    │   Client    │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │    Nginx    │ (Port 80, 443)
                    │  (Reverse   │
                    │   Proxy)    │
                    └──────┬──────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
┌────────▼────────┐ ┌──────▼──────┐ ┌───────▼───────┐
│  FastAPI +      │ │  PostgreSQL │ │     Redis     │
│  Frontend       │ │  (Database) │ │ (Cache/Queue) │
│  (Port 8000)    │ │  (Port 5432)│ │  (Port 6379)  │
│                 │ │             │ │               │
│ ┌─────────────┐ │ │             │ │               │
│ │   Celery    │ │ │             │ │               │
│ │   Worker    │ │ │             │ │               │
│ └─────────────┘ │ │             │ │               │
│ ┌─────────────┐ │ │             │ │               │
│ │   Celery    │ │ │             │ │               │
│ │    Beat     │ │ │             │ │               │
│ └─────────────┘ │ │             │ │               │
└─────────────────┘ └─────────────┘ └───────────────┘
```

## 🔐 Security Checklist

- [ ] Change `SECRET_KEY` to strong random value (min 32 chars)
- [ ] Set `APP_ENV=production`
- [ ] Configure HTTPS/SSL in nginx
- [ ] Change database password
- [ ] Enable firewall (only allow ports 80, 443, 5432)
- [ ] Set up database backups
- [ ] Configure log rotation
- [ ] Enable monitoring/alerting

## 📝 Common Commands

### Register New Tenant

```bash
curl -X POST http://localhost/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_name": "My Company",
    "tenant_slug": "my-company",
    "email": "admin@mycompany.com",
    "password": "SecurePass123!",
    "first_name": "Admin",
    "last_name": "User"
  }'
```

### Login

```bash
curl -X POST http://localhost/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@mycompany.com",
    "password": "SecurePass123!"
  }'
```

### API Health Check

```bash
curl http://localhost/health
```

## 🔧 Troubleshooting

### API Not Starting

```bash
# Check logs
docker-compose logs api

# Restart service
docker-compose restart api
```

### Database Connection Issues

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Test connection
docker exec -it nucrm_postgres psql -U nucrm -c "SELECT 1"
```

### Celery Worker Issues

```bash
# Check worker logs
docker-compose logs celery_worker

# Restart worker
docker-compose restart celery_worker
```

### Nginx 502 Bad Gateway

```bash
# Check API is running
curl http://localhost:8000/health

# Check nginx config
docker exec nucrm_nginx nginx -t

# Restart nginx
docker-compose restart nginx
```

## 📈 Monitoring

### View Real-time Logs

```bash
docker-compose logs -f
```

### Check Resource Usage

```bash
docker stats
```

### Database Size

```bash
docker exec -it nucrm_postgres psql -U nucrm -c \
  "SELECT pg_size_pretty(pg_database_size('nucrm'));"
```

## 🔄 Updates

### Update Code

```bash
git pull
docker-compose up -d --build
```

### Update Dependencies

```bash
# Edit requirements.txt
docker-compose up -d --build
```

## 💾 Backups

### Database Backup

```bash
docker exec nucrm_postgres pg_dump -U nucrm nucrm > backup.sql
```

### Database Restore

```bash
cat backup.sql | docker exec -i nucrm_postgres psql -U nucrm nucrm
```

## 🎯 Production Deployment

### For Production:

1. **Use Docker Swarm or Kubernetes** for orchestration
2. **Set up load balancer** for high availability
3. **Configure SSL certificates** (Let's Encrypt)
4. **Set up monitoring** (Prometheus, Grafana)
5. **Configure logging** (ELK stack)
6. **Enable automatic backups**
7. **Set up CI/CD pipeline**

### Example Kubernetes Deployment

See `k8s/` directory for Kubernetes manifests.

## 📞 Support

- **Documentation**: http://localhost/docs
- **Issues**: GitHub Issues
- **Email**: support@nucrm.com

---

**nucrm** - Built with FastAPI, HTMX, PostgreSQL, Redis, and Celery
