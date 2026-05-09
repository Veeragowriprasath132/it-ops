# ?? IT Operations Performance Insights Dashboard

Professional-Grade Real-Time Dashboard for IT Operations Management

## ?? Overview

A comprehensive IT operations dashboard providing:

- ?? Real-Time KPIs - Tickets, SLA compliance, team efficiency
- ?? Team Analytics - Performance metrics, member insights
- ?? Ticket Management - Full lifecycle tracking
- ?? Visual Analytics - Charts, trends, insights
- ??? Database Integration - SQLite, SQL Server, PostgreSQL, MySQL
- ?? Power BI Ready - Pre-built DAX measures
- ?? RESTful API - Real-time endpoints

## ? Quick Start (5 Minutes)

1. Navigate to project
2. Create venv: python -m venv venv; .\venv\Scripts\Activate.ps1
3. Install: pip install -r requirements.txt
4. Initialize: python scripts/init_db.py
5. Start backend: python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
6. Start frontend: cd web; python -m http.server 8080
7. Open: http://localhost:8080

## 🚀 Docker & Cloud Deployment

**NEW:** Project is now fully containerized and cloud-ready!

### Quick Docker Start
```powershell
# Build and run locally
docker build -t it-ops-dashboard:latest .
docker run -p 8000:8000 it-ops-dashboard:latest

# Or use Docker Compose
docker-compose up
```

### Deploy to AWS
```powershell
# One-command deployment to AWS App Runner
.\deploy.ps1 -Action deploy-apprunner -Environment prod
```

📚 **Deployment Documentation:**
- [DOCKER_QUICK_START.md](./DOCKER_QUICK_START.md) - Docker setup & local testing
- [AWS_DEPLOYMENT_SOLUTIONS.md](./AWS_DEPLOYMENT_SOLUTIONS.md) - 5 AWS deployment options
- [DEPLOYMENT_INTEGRATION.md](./DEPLOYMENT_INTEGRATION.md) - Complete integration guide

## 📖 Documentation

- [GETTING_STARTED.md](./GETTING_STARTED.md) - Quick setup guide
- [DATABASE_SETUP.md](./DATABASE_SETUP.md) - Database configuration
- [SQLSERVER_SETUP.md](./SQLSERVER_SETUP.md) - SQL Server & Docker
- [POWERBI_SETUP.md](./POWERBI_SETUP.md) - Power BI integration

## ?? Testing

`powershell
python scripts/test_connections.py
python scripts/performance_monitor.py
`

## ?? Status

? Production Ready - Phase 9: Real-Time Database Integration Complete

?? [Get Started ?](./GETTING_STARTED.md)
