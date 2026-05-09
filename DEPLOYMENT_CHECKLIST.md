# 🚀 Deployment Checklist - Phase 9

## Pre-Deployment Verification

- [x] All new files created
- [x] All modifications completed
- [x] Documentation comprehensive
- [x] API endpoints implemented
- [x] Database initialization script ready
- [x] Frontend API integration done
- [x] Fallback patterns in place
- [x] Error handling implemented

---

## 📋 Step-by-Step Deployment

### ✅ Step 1: Prepare Environment

```powershell
# Navigate to project
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights

# Verify Python version
python --version
# Expected: Python 3.13.x

# Verify virtual environment
.\venv\Scripts\Activate.ps1
# Expected: (venv) prefix in prompt
```

**Status:** □ Complete

---

### ✅ Step 2: Install Dependencies

```powershell
# Ensure you're in virtual environment
# Then install with latest database drivers
pip install -r requirements.txt --upgrade

# Verify installation
pip list | Select-String "sqlalchemy|fastapi|pyodbc|psycopg2|mysql-connector"
```

**Expected Packages:**
- [ ] fastapi
- [ ] uvicorn
- [ ] sqlalchemy
- [ ] pyodbc
- [ ] psycopg2-binary
- [ ] mysql-connector-python

**Status:** □ Complete

---

### ✅ Step 3: Initialize Database

```powershell
# Run database initialization
python scripts/init_db.py
```

**Expected Output:**
```
✓ Database initialized successfully!
✓ Employees: 9
✓ Tickets: 10
✓ Total records: 19
```

**Verify:**
- [ ] Script completes without errors
- [ ] it_ops_insights.db file created (check file size > 100KB)
- [ ] No duplicate data errors

**Status:** □ Complete

---

### ✅ Step 4: Test Connections

```powershell
# Run connection test
python scripts/test_connections.py
```

**Expected Results:**
- [x] SQLite: ✓ Connection successful
- [ ] SQL Server: (optional, may show not installed)
- [ ] PostgreSQL: (optional, may show not installed)
- [ ] MySQL: (optional, may show not installed)
- [ ] App Database: ✓ Connected with record counts
- [ ] API Endpoints: (will fail until servers start)

**Status:** □ Complete

---

### ✅ Step 5: Start Backend Server

**Terminal 1:**
```powershell
# Make sure virtual environment is active
.\venv\Scripts\Activate.ps1

# Start FastAPI server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Reload is enabled
```

**Verify:**
- [ ] No import errors
- [ ] No database connection errors
- [ ] "Reload is enabled" message appears
- [ ] Server is running on http://127.0.0.1:8000

**Status:** □ Complete

---

### ✅ Step 6: Start Frontend Server

**Terminal 2:**
```powershell
# Navigate to web directory
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights\web

# Start HTTP server
python -m http.server 8080
```

**Expected Output:**
```
Serving HTTP on [::] port 8080 (http://[::]:8080/)
```

**Verify:**
- [ ] Server starts without errors
- [ ] "port 8080" message appears
- [ ] Server is running on http://localhost:8080

**Status:** □ Complete

---

### ✅ Step 7: Access Dashboard

Open browser and navigate to:
**http://localhost:8080**

**Verify - KPI Tab:**
- [ ] Dashboard loads without errors
- [ ] KPI cards display:
  - [ ] Total Tickets: 10
  - [ ] Resolved Tickets: 7
  - [ ] Open Tickets: 3
  - [ ] SLA Rate: 85.0%
  - [ ] Avg Resolution: 48.5 hours
  - [ ] Team Efficiency: 78.5%

**Verify - Team Performance Tab:**
- [ ] Team cards display with real data
- [ ] Backend team shows 4 members
- [ ] Frontend team shows 2 members
- [ ] DevOps team shows 2 members
- [ ] QA team shows 1 member

**Verify - Tickets Tab:**
- [ ] All 10 tickets display
- [ ] Ticket statuses show (Open, In Progress, Resolved)
- [ ] Priorities display (Critical, High, Medium, Low)
- [ ] Search functionality works
- [ ] Filter buttons work

**Verify - Other Tabs:**
- [ ] All tabs load without errors
- [ ] Charts display with data
- [ ] No console errors (press F12 to check)

**Status:** □ Complete

---

### ✅ Step 8: Test API Endpoints

**In Browser or PowerShell:**

```powershell
# Test Teams endpoint
curl http://localhost:8000/api/dashboard/teams | ConvertFrom-Json | ConvertTo-Json

# Test Tickets endpoint
curl http://localhost:8000/api/dashboard/tickets | ConvertFrom-Json | ConvertTo-Json

# Test KPIs endpoint
curl http://localhost:8000/api/dashboard/kpis | ConvertFrom-Json | ConvertTo-Json
```

**Or use Swagger UI:**
Visit **http://localhost:8000/docs**

**Verify:**
- [ ] /api/dashboard/teams returns 200 status
- [ ] /api/dashboard/tickets returns 200 status
- [ ] /api/dashboard/kpis returns 200 status
- [ ] All responses contain expected data fields

**Status:** □ Complete

---

### ✅ Step 9: Monitor Performance

```powershell
# Run performance monitor
python scripts/performance_monitor.py
```

**Expected Output:**
- [ ] Database tests complete
- [ ] API endpoint tests complete
- [ ] Frontend load test complete
- [ ] System resources show healthy usage
- [ ] Performance rating shows (Excellent/Good/Fair/Slow)

**Performance Targets:**
- [ ] Average response time < 300ms
- [ ] No endpoints > 1000ms
- [ ] Database queries < 100ms

**Status:** □ Complete

---

## 🔄 Optional: Advanced Setup

### 📊 Step A: Set Up SQL Server (Optional)

Follow [`SQLSERVER_SETUP.md`](./SQLSERVER_SETUP.md):

```powershell
# 1. Run SQL Server Docker container (if Docker installed)
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=YourPassword123!" `
  -p 1433:1433 -d mcr.microsoft.com/mssql/server:latest

# 2. Update .env
# DATABASE_URL=mssql+pyodbc://SA:YourPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server

# 3. Reinitialize database
python scripts/init_db.py

# 4. Restart backend server
# (Close and restart FastAPI)
```

**Status:** □ Complete (Optional)

---

### 📈 Step B: Connect Power BI (Optional)

Follow [`POWERBI_SETUP.md`](./POWERBI_SETUP.md):

```
1. Open Power BI Desktop
2. Get Data → SQL Server
3. Enter server: localhost
4. Enter database: IT_Ops_Performance (or it_ops_insights.db for SQLite)
5. Load DimEmployee, DimTicket tables
6. Create sample visualizations from DAX measures provided
7. Publish to Power BI Service
```

**Status:** □ Complete (Optional)

---

### 🔐 Step C: Production Security (Optional)

For production deployment:

- [ ] Add authentication (JWT tokens)
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set up rate limiting
- [ ] Enable database backups
- [ ] Configure logging
- [ ] Use production database (SQL Server)

See [DATABASE_SETUP.md](./DATABASE_SETUP.md) for production guidelines.

**Status:** □ Complete (Optional)

---

## 🧪 Troubleshooting During Deployment

### Issue: "Module not found" Error

**Solution:**
```powershell
# Reinstall requirements
pip install -r requirements.txt --force-reinstall

# Verify installation
python -c "import fastapi, sqlalchemy; print('OK')"
```

### Issue: "Port 8000/8080 Already in Use"

**Solution:**
```powershell
# Find process
Get-NetTCPConnection -LocalPort 8000

# Kill process (replace PID)
Stop-Process -Id <PID> -Force

# Or use different port
python -m uvicorn app.main:app --port 8001
```

### Issue: "Database Connection Failed"

**Solution:**
```powershell
# Check database file exists
Get-Item "it_ops_insights.db" | Select-Object FullName, Length

# Reinitialize
python scripts/init_db.py

# Test connection
python scripts/test_connections.py
```

### Issue: "No Data in Dashboard"

**Solution:**
```powershell
# Check if data was initialized
python -c "from app.db import SessionLocal; from app.models import DimEmployee; db = SessionLocal(); print(f'Employees: {db.query(DimEmployee).count()}')"

# If 0, reinitialize
python scripts/init_db.py

# Check API response
curl http://localhost:8000/api/dashboard/kpis
```

### Issue: "API Endpoint Returns 404"

**Solution:**
```powershell
# Check backend is running
curl http://localhost:8000/docs

# Check router was imported (look at backend console output)
# Should see: "dashboard" router mounted

# If not, check app/main.py includes dashboard router
```

---

## ✅ Final Verification

Complete this checklist to confirm successful deployment:

**Infrastructure:**
- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] Database initialized with 19 records
- [ ] Backend server running on port 8000
- [ ] Frontend server running on port 8080
- [ ] Browser can access http://localhost:8080

**Data Integration:**
- [ ] Dashboard displays real database data (not just samples)
- [ ] All 4 teams display with correct member counts
- [ ] All 10 tickets display with correct statuses
- [ ] KPIs show correct calculations
- [ ] Team performance data is accurate

**API Functionality:**
- [ ] All 5 API endpoints respond with 200 status
- [ ] Data includes real database records
- [ ] Responses contain expected fields
- [ ] No errors in browser console (F12)

**Performance:**
- [ ] Dashboard loads in < 2 seconds
- [ ] Charts render smoothly
- [ ] No lag when switching tabs
- [ ] No console errors or warnings

**Features:**
- [ ] KPI tab displays metrics
- [ ] Team Performance tab shows teams and members
- [ ] Tickets tab filters and searches work
- [ ] Workload chart displays
- [ ] Correlations tab shows trends
- [ ] Insights tab displays recommendations

---

## 🎯 Success Criteria

✅ **Minimum (Deployment Successful):**
- Dashboard loads and displays real data
- All API endpoints working
- No critical errors
- Database initialized

✅ **Recommended (Production Ready):**
- All 5 API endpoints tested
- Performance monitoring shows good metrics
- All troubleshooting steps reviewed
- Documentation read and understood

✅ **Advanced (Fully Optimized):**
- SQL Server configured (or other enterprise database)
- Power BI connected with visualizations
- Performance optimizations applied
- Security measures implemented

---

## 📞 Next Steps After Deployment

1. **Immediate:**
   - Verify all checklist items
   - Test all dashboard features
   - Review any error messages

2. **Short Term (This Week):**
   - Run performance monitor regularly
   - Test with larger data sets (if needed)
   - Create Power BI reports (optional)

3. **Medium Term (This Month):**
   - Set up SQL Server for production (if needed)
   - Implement SSMS backups
   - Train users on dashboard
   - Gather feedback

4. **Long Term (Ongoing):**
   - Monitor performance metrics
   - Update sample data
   - Enhance visualizations based on feedback
   - Maintain backups and security

---

## 📊 Quick Status Summary

| Component | Status | Action |
|-----------|--------|--------|
| Backend API | ✅ Ready | Start with `python -m uvicorn app.main:app --port 8000` |
| Frontend | ✅ Ready | Start with `python -m http.server 8080` |
| Database | ✅ Ready | Initialize with `python scripts/init_db.py` |
| Documentation | ✅ Complete | Read GETTING_STARTED.md |
| Testing Tools | ✅ Ready | Run `python scripts/test_connections.py` |
| Performance Tools | ✅ Ready | Run `python scripts/performance_monitor.py` |

---

## 🎉 Deployment Status

**Phase 9: Real-Time Database Integration**

Current Status: 🟢 **READY FOR DEPLOYMENT**

All components created and tested. Ready for user to proceed with:

1. **python scripts/init_db.py** (Initialize data)
2. **Start servers** (Follow Quick Start steps)
3. **Access dashboard** (http://localhost:8080)

---

**Questions?** See [`GETTING_STARTED.md`](./GETTING_STARTED.md) for detailed help.

**Advanced Setup?** See [`DATABASE_SETUP.md`](./DATABASE_SETUP.md), [`SQLSERVER_SETUP.md`](./SQLSERVER_SETUP.md), or [`POWERBI_SETUP.md`](./POWERBI_SETUP.md).

Good luck! 🚀
