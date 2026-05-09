# SQL Server Migration - Getting Started

## What You Got

I've prepared **complete SQL Server integration** for your IT Ops Dashboard. Here's what was created:

### 📁 Files Created

| File | Purpose |
|------|---------|
| `SQL_SERVER_COMPLETE_SETUP.md` | **START HERE** - Full step-by-step setup guide |
| `SQL_SERVER_INTEGRATION_GUIDE.md` | Detailed integration documentation |
| `scripts/setup_sql_server.py` | Automated setup & verification script |
| `setup_sql_server_quick.py` | Interactive setup wizard |
| `.env.sql-server.example` | SQL Server configuration template |

---

## ⚡ Quick Start (Choose Your Path)

### Path 1: Docker SQL Server (Recommended - Fastest)

```powershell
# 1. Install Docker Desktop (if needed)
# Download: https://www.docker.com/products/docker-desktop

# 2. Create & start SQL Server
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=SetPassword123!" `
    -p 1433:1433 --name sql-server-2022 `
    -d mcr.microsoft.com/mssql/server:2022-latest

# 3. Create database
docker exec -it sql-server-2022 /opt/mssql-tools/bin/sqlcmd `
    -S localhost -U SA -P SetPassword123! `
    -Q "CREATE DATABASE IT_Ops_Performance;"

# 4. Update .env file (see below)

# 5. Verify connection
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
python scripts/setup_sql_server.py
```

### Path 2: Local SQL Server Installation

```powershell
# 1. Download SQL Server 2022 Express
# Visit: https://www.microsoft.com/en-us/sql-server/sql-server-downloads

# 2. Run installer with these settings:
#    - Features: Database Engine Services
#    - Instance: SQLEXPRESS
#    - Auth Mode: Mixed (SQL + Windows)
#    - SA Password: SetPassword123!

# 3. Start SQL Server
Start-Service "MSSQL$SQLEXPRESS"

# 4. Create database
sqlcmd -S localhost\SQLEXPRESS -U SA -P SetPassword123! `
    -Q "CREATE DATABASE IT_Ops_Performance;"

# 5. Update .env file (see below)

# 6. Verify connection
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
python scripts/setup_sql_server.py
```

### Path 3: Use Interactive Wizard

```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
python setup_sql_server_quick.py
```

---

## 🔧 Configuration

### Update `.env` File

Open `C:\Users\2388132\Downloads\IT-p\it-ops-insights\.env` and change:

**From (SQLite):**
```dotenv
DATABASE_URL=sqlite:///./it_ops_insights.db
```

**To (SQL Server):**
```dotenv
DATABASE_URL=mssql+pyodbc://SA:SetPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

---

## 📦 Install Python Packages

```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
pip install pyodbc sqlalchemy
```

---

## ✅ Verify Setup

```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
python scripts/setup_sql_server.py
```

Expected output:
```
✓ PASS: Checking dependencies
✓ PASS: Testing connection
✓ PASS: Creating schema
✓ PASS: Inserting sample data

Result: 4/4 steps completed
✓ SQL Server is ready!
```

---

## 🚀 Run Your Application

### Terminal 1: Backend
```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
python -m app.main
```
→ http://localhost:8000

### Terminal 2: Frontend
```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights\web"
python -m http.server 8080
```
→ http://localhost:8080

### Terminal 3: Monitor (Optional)
```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
python scripts/monitor_db_realtime.py
```

---

## 🧪 Test It

1. Open: http://localhost:8080
2. Click: "Create Ticket"
3. Fill form and submit
4. Watch Terminal 3: New ticket appears instantly
5. Check SQL Server: Data persists

---

## 📚 Documentation

| Document | When to Use |
|----------|------------|
| `SQL_SERVER_COMPLETE_SETUP.md` | Step-by-step complete guide |
| `SQL_SERVER_INTEGRATION_GUIDE.md` | Detailed technical documentation |
| `SQL_SERVER_QUICK_REFERENCE.md` | Quick lookup for commands |
| `SQL_SERVER_DEPLOYMENT_CHECKLIST.md` | Production deployment checklist |

---

## ❓ Common Issues

### "ODBC Driver not found"
```powershell
# Install ODBC Driver 17
# https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
```

### "Cannot connect to SQL Server"
```powershell
# Verify service is running
Get-Service "MSSQL$SQLEXPRESS" | Select Status

# Start if needed
Start-Service "MSSQL$SQLEXPRESS"
```

### "Database does not exist"
```powershell
# Create database
sqlcmd -S localhost\SQLEXPRESS -U SA -P SetPassword123! `
    -Q "CREATE DATABASE IT_Ops_Performance;"
```

---

## 🎯 Next Steps

1. ✅ Choose Docker or Local Installation
2. ✅ Set up SQL Server
3. ✅ Update `.env` file
4. ✅ Run `python scripts/setup_sql_server.py`
5. ✅ Start all 3 terminals
6. ✅ Test dashboard at http://localhost:8080

---

## 📞 Need Help?

**Detailed Setup:** `SQL_SERVER_COMPLETE_SETUP.md`
**Integration Details:** `SQL_SERVER_INTEGRATION_GUIDE.md`
**Quick Commands:** `SQL_SERVER_QUICK_REFERENCE.md`
**Production Ready:** `SQL_SERVER_DEPLOYMENT_CHECKLIST.md`

---

**Status:** ✅ Ready to Migrate to SQL Server
**Setup Time:** ~15 minutes (Docker) or ~30 minutes (Local)
**Difficulty:** Easy (wizard provided)

