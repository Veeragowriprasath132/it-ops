# 🚀 SQL Server Deployment - Quick Reference Card

Print this or keep it open while deploying!

---

## 📋 Quick Commands

```powershell
# Navigate to project
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights

# Activate environment
.\venv\Scripts\Activate.ps1

# Configure SQL Server automatically
python scripts/configure_sqlserver.py

# Initialize database
python scripts/init_db.py

# Test connections
python scripts/test_connections.py

# Monitor performance
python scripts/performance_monitor.py

# Start backend (Terminal 1)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Start frontend (Terminal 2)
cd web
python -m http.server 8080

# Access dashboard
http://localhost:8080
```

---

## 🔧 Installation Checklist

- [ ] Download SQL Server Express
  - https://www.microsoft.com/en-us/sql-server/sql-server-downloads
  
- [ ] Install SQL Server Express
  - Mixed Mode authentication (SA + Windows)
  - SA Password: `YourPassword123!`
  
- [ ] Install ODBC Driver 17
  - https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
  - Or: `winget install Microsoft.ODBCDriver17forSQLServer`
  
- [ ] (Optional) Install SSMS
  - https://learn.microsoft.com/en-us/sql/ssms/download-sql-server-management-studio-ssms
  
- [ ] Create database `IT_Ops_Performance`
  - Via SSMS or SQL script: `CREATE DATABASE IT_Ops_Performance;`

---

## 🔑 Connection String

After running `python scripts/configure_sqlserver.py`, you'll get:

```env
DATABASE_URL=mssql+pyodbc://SA:YourPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

**Update .env with this string!**

---

## 📊 Deployment Steps

### Step 1: Install (15 min)
```
□ Download SQL Server Express
□ Run installer (Mixed Mode auth)
□ Install ODBC Driver 17
□ Create database IT_Ops_Performance
```

### Step 2: Configure (5 min)
```
□ cd project directory
□ Activate venv
□ python scripts/configure_sqlserver.py
□ Copy connection string from output
□ Update .env with connection string
```

### Step 3: Initialize (5 min)
```
□ python scripts/init_db.py
□ Verify 9 employees + 10 tickets created
```

### Step 4: Deploy (5 min)
```
□ Terminal 1: Start backend (uvicorn)
□ Terminal 2: Start frontend (http.server)
□ Open http://localhost:8080
```

### Step 5: Verify (5 min)
```
□ Dashboard loads
□ KPI cards show data
□ Teams tab shows 9 employees
□ Tickets tab shows 10 tickets
□ python scripts/test_connections.py passes
```

**Total Time: ~35 minutes**

---

## 🆘 Quick Troubleshooting

### "ODBC Driver 17 not found"
```powershell
winget install Microsoft.ODBCDriver17forSQLServer
```

### "Server does not exist"
Try different server names:
- `localhost`
- `127.0.0.1`
- `(local)`
- `.`
- `.\SQLEXPRESS`

### "Login failed for user 'SA'"
1. Verify password in .env matches SA password
2. Check SQL Server is running:
   ```powershell
   Get-Service -Name "MSSQLSERVER"
   ```
3. Verify SA account is enabled

### "Database does not exist"
```powershell
python scripts/init_db.py
```

### "No data in dashboard"
```powershell
python scripts/test_connections.py
python scripts/performance_monitor.py
```

---

## 📚 Documentation

| Need | Document |
|------|----------|
| Installation | SQL_SERVER_DIRECT_SETUP.md |
| Deployment | SQL_SERVER_DEPLOYMENT_CHECKLIST.md |
| Quick Start | SQL_SERVER_DEPLOYMENT_READY.md |
| All Docs | DOCUMENTATION_INDEX.md |
| General Help | GETTING_STARTED.md |

---

## 🎯 Server Configuration

### SQL Server Express Settings
- **Edition:** Express (free)
- **Instance Name:** MSSQLSERVER or SQLEXPRESS
- **Authentication:** Mixed (SQL Server + Windows)
- **SA Account:** Enabled
- **SA Password:** YourPassword123!
- **Service Account:** NT SERVICE\MSSQLSERVER

### ODBC Settings
- **Driver:** ODBC Driver 17 for SQL Server
- **Version:** Latest
- **Configuration:** Default

### Connection Settings
- **Server:** localhost (or 127.0.0.1)
- **Port:** 1433 (default)
- **Database:** IT_Ops_Performance
- **User:** SA
- **Password:** YourPassword123!

---

## 📊 Verification Commands

```powershell
# Check SQL Server is running
Get-Service -Name "MSSQLSERVER"

# Check ODBC driver
Get-OdbcDriver | Select-Object Name

# Test connection
python scripts/test_connections.py

# Monitor performance
python scripts/performance_monitor.py

# Check port 1433
netstat -an | Select-String "1433"

# Check database exists
sqlcmd -S localhost -U SA -P YourPassword123! -Q "SELECT name FROM sys.databases WHERE name='IT_Ops_Performance'"
```

---

## 🚀 Dashboard URLs

| URL | Purpose |
|-----|---------|
| http://localhost:8080 | Dashboard |
| http://localhost:8000/docs | API Documentation |
| http://localhost:8000/api/dashboard/teams | Teams API |
| http://localhost:8000/api/dashboard/tickets | Tickets API |
| http://localhost:8000/api/dashboard/kpis | KPIs API |

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| .env | Configuration (database connection) |
| scripts/configure_sqlserver.py | Automated configuration |
| scripts/init_db.py | Database initialization |
| scripts/test_connections.py | Connection testing |
| scripts/performance_monitor.py | Performance monitoring |
| web/index.html | Dashboard UI |
| web/app.js | Frontend logic |
| app/main.py | Backend API |
| app/routers/dashboard.py | Real-time endpoints |

---

## 💡 Pro Tips

### Fastest Setup
```powershell
# Install SQL Server Express
# Install ODBC Driver 17
python scripts/configure_sqlserver.py
python scripts/init_db.py
python -m uvicorn app.main:app --reload &
cd web; python -m http.server 8080
```

### Keep It Running
```powershell
# Terminal stays open if error occurs
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Background Process
```powershell
# Start and detach from terminal
Start-Process python -ArgumentList "-m uvicorn app.main:app --reload"
```

---

## ✅ Success Checklist

You're done when:
- [ ] SQL Server is running
- [ ] Database `IT_Ops_Performance` exists
- [ ] ODBC Driver 17 is installed
- [ ] .env has SQL Server connection string
- [ ] `python scripts/init_db.py` completed
- [ ] Dashboard loads at http://localhost:8080
- [ ] Data displays from SQL Server
- [ ] `test_connections.py` shows all green

---

## 📞 Need Help?

1. **Read:** SQL_SERVER_DIRECT_SETUP.md
2. **Run:** `python scripts/configure_sqlserver.py`
3. **Test:** `python scripts/test_connections.py`
4. **Check:** SQL_SERVER_DEPLOYMENT_CHECKLIST.md

---

## 🔐 Security Notes

- Default SA password: `YourPassword123!`
- **Change this for production!**
- Use Windows Authentication when possible
- Enable encryption for remote connections
- Set strong password policies

---

**Print this card or bookmark it!**

**Ready to deploy? Start with SQL_SERVER_DIRECT_SETUP.md**
