# 🚀 nucrm in GitHub Codespaces

### A Product of abetworks.in

This guide shows you how to run nucrm in GitHub Codespaces.

---

## ⚡ Quick Start

### 1. Open in Codespaces

Click the button below to open nucrm in a Codespace:

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/abetworks/nucrm)

### 2. Wait for Setup

Codespaces will automatically:
- Create a new development container
- Install all dependencies
- Start PostgreSQL, Redis, and the API
- Forward port 8000

### 3. Access the Application

Once the container is ready:

1. **Click on "Ports" tab** in VS Code (bottom panel)
2. **Find port 8000** (labeled "nucrm API")
3. **Click the globe icon** 🌐 to open in browser
4. **Or click "Open in Browser"** from the notification

### 4. Access URLs

| Service | URL |
|---------|-----|
| **API** | `https://YOUR-CODESPACE-NAME-8000.app.github.dev` |
| **API Docs** | `https://YOUR-CODESPACE-NAME-8000.app.github.dev/docs` |
| **ReDoc** | `https://YOUR-CODESPACE-NAME-8000.app.github.dev/redoc` |
| **Health** | `https://YOUR-CODESPACE-NAME-8000.app.github.dev/health` |

---

## 📋 Step-by-Step Instructions

### Step 1: Open Ports Panel

In VS Code within Codespaces:
- Look at the bottom panel
- Click on **"Ports"** tab
- If you don't see it, go to: `View` → `Panel` → `Ports`

### Step 2: Forward Port 8000

If port 8000 is not automatically forwarded:
1. Click **"Forward a Port"**
2. Type: `8000`
3. Press Enter
4. Right-click on the port → **Port Visibility** → **Public**

### Step 3: Open in Browser

- Click the **globe icon** 🌐 next to port 8000
- Or right-click → **Open in Browser**

### Step 4: Test the API

You should see the API documentation at:
```
https://YOUR-CODESPACE-NAME-8000.app.github.dev/docs
```

---

## 🧪 Test the Application

### 1. Register a New Tenant

Go to the API docs and click on `POST /auth/register`, then "Try it out":

```json
{
  "tenant_name": "My Company",
  "tenant_slug": "my-company",
  "email": "admin@mycompany.com",
  "password": "SecurePass123!",
  "first_name": "Admin",
  "last_name": "User"
}
```

Click **"Execute"** to register.

### 2. Login

Use `POST /auth/login` with your credentials to get an access token.

### 3. Explore the API

Now you can use all the CRM endpoints!

---

## 🛠️ Commands

### Start Services

```bash
cd nucrm
docker-compose up -d
```

### View Logs

```bash
# All services
docker-compose logs -f

# Just the API
docker-compose logs -f api

# Database
docker-compose logs -f postgres
```

### Stop Services

```bash
docker-compose down
```

### Restart Services

```bash
docker-compose restart
```

---

## 🔧 Troubleshooting

### Port Not Forwarding

1. Make sure port is set to **Public**
2. Try closing and reopening the port
3. Refresh the Codespaces browser window

### API Not Starting

Check the logs:
```bash
docker-compose logs api
```

Common issues:
- Database not ready → Wait 30 seconds and restart
- Port already in use → Check if another process is using 8000

### Database Connection Error

Wait for PostgreSQL to be healthy:
```bash
docker-compose ps
```

Wait until you see `(healthy)` status.

---

## 📊 Services Running

| Service | Port | Status |
|---------|------|--------|
| **FastAPI + Frontend** | 8000 | ✅ Auto-forwarded |
| **PostgreSQL** | 5432 | ✅ Auto-forwarded |
| **Redis** | 6379 | ✅ Auto-forwarded |
| **Celery Worker** | - | ✅ Running in API container |
| **Celery Beat** | - | ✅ Running in API container |

---

## 💡 Tips

1. **Keep Codespace Running**: Codespaces will auto-sleep after 30 minutes of inactivity
2. **Save Your Work**: All changes are automatically saved to your repository
3. **Use VS Code Terminal**: Press `Ctrl + `` ` `` to open terminal
4. **Access via Mobile**: You can access the app from your phone using the Codespaces URL

---

## 🏢 About abetworks.in

**nucrm** is a product of **abetworks.in** - Enterprise software solutions.

- **Website**: https://abetworks.in
- **Support**: support@abetworks.in
- **Documentation**: https://docs.abetworks.in/nucrm

---

**Copyright © 2024 abetworks.in. All rights reserved.**
