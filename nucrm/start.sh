#!/bin/bash
# nucrm Deployment Startup Script
# Starts all services: API, Frontend, Celery Worker, Celery Beat

set -e

echo "🚀 Starting nucrm..."

# Add backend to Python path
export PYTHONPATH="/app/backend:$PYTHONPATH"

# Check if running in Docker
if [ -f /.dockerenv ]; then
    echo "🐳 Running in Docker"
    
    # Start Celery worker in background
    echo "📦 Starting Celery worker..."
    cd /app && celery -A celery_worker worker --loglevel=info --concurrency=2 > /var/log/celery_worker.log 2>&1 &
    
    # Start Celery beat in background
    echo "⏰ Starting Celery beat..."
    cd /app && celery -A celery_worker beat --loglevel=info > /var/log/celery_beat.log 2>&1 &
    
    # Wait for services to be ready
    echo "⏳ Waiting for database..."
    sleep 5
    
    # Start FastAPI with Uvicorn
    echo "⚡ Starting FastAPI server..."
    cd /app/backend && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
else
    echo "💻 Running locally"
    
    # Activate virtual environment if exists
    if [ -d "venv" ]; then
        source venv/bin/activate
    fi
    
    # Start all services with supervisor or systemd in production
    echo "⚠️  For local development, use docker-compose instead"
    echo "   docker-compose up -d"
    exit 1
fi
