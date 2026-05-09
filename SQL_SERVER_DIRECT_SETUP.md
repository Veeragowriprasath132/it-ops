# 🚀 SQL Server Deployment Guide (Direct Setup)

Since Docker isn't available, here are your SQL Server deployment options:

## Option 1: SQL Server Express (Recommended - Free)

### Step 1: Download SQL Server Express
1. Visit: https://www.microsoft.com/en-us/sql-server/sql-server-downloads
2. Click "Download now" for SQL Server 2022 Express
3. Run the installer

### Step 2: Installation Settings
- **Edition:** Express (free)
- **Installation Type:** Basic
- **Instance Name:** `SQLEXPRESS` (or `MSSQLSERVER` for default)
- **Authentication Mode:** 
  - Choose "Mixed Mode" (SQL Server + Windows authentication)
  - Set SA password: `YourPassword123!`
- **Service Account:** Use default NT SERVICE\MSSQLSERVER

### Step 3: Verify Installation
```powershell
# Check if SQL Server is running
Get-Service -Name "MSSQLSERVER" -ErrorAction SilentlyContinue

# Or for Express:
Get-Service -Name "MSSQL$SQLEXPRESS" -ErrorAction SilentlyContinue
```

---

## Option 2: SQL Server Developer Edition (Free - More Features)

Download from: https://www.microsoft.com/en-us/sql-server/sql-server-downloads

Same installation as Option 1, but with more features.

---

## Option 3: Use Existing SQL Server (if already installed)

If you have SQL Server already running on your machine, proceed to Step 4 below.

---

## Step 4: Install SQL Server Management Studio (SSMS)

Download: https://learn.microsoft.com/en-us/sql/ssms/download-sql-server-management-studio-ssms

**Key features:**
- Visual database management
- Query editor
- Data import/export

---

## Step 5: Configure Database Connection

### A. Create Database via SSMS

1. Open SSMS
2. Connect to: `localhost` (or `.\SQLEXPRESS` for Express)
3. Right-click "Databases" → New Database
4. **Name:** `IT_Ops_Performance`
5. **Default Location:** C:\Program Files\Microsoft SQL Server\MSSQL16.MSSQLSERVER\MSSQL\DATA
6. Click OK

### B. Or: Create via SQL Script

```sql
CREATE DATABASE IT_Ops_Performance;
GO
```

---

## Step 6: Update Python Connection Configuration

### Option A: With SQL Authentication (SA Account)

Update `.env`:
```env
DATABASE_URL=mssql+pyodbc://SA:YourPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

### Option B: With Windows Authentication

Update `.env`:
```env
DATABASE_URL=mssql+pyodbc:///?Trusted_Connection=yes;Server=localhost;Database=IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

---

## Step 7: Install ODBC Driver

```powershell
# This is required for pyodbc to connect to SQL Server

# Download from: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

# Or via Windows Package Manager:
winget install Microsoft.ODBCDriver17forSQLServer

# Verify installation:
Get-OdbcDriver | Select-Object Name
```

You should see: **ODBC Driver 17 for SQL Server**

---

## Step 8: Test ODBC Connection (PowerShell)

```powershell
# Test connection from PowerShell

$connectionString = "Driver={ODBC Driver 17 for SQL Server};Server=localhost;UID=SA;PWD=YourPassword123!;"

$connection = New-Object System.Data.Odbc.OdbcConnection($connectionString)
try {
    $connection.Open()
    Write-Host "✓ SQL Server connection successful!" -ForegroundColor Green
    $connection.Close()
}
catch {
    Write-Host "✗ Connection failed: $_" -ForegroundColor Red
}
```

---

## Step 9: Initialize Database with Sample Data

```powershell
# Navigate to project
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run initialization script
python scripts/init_db.py
```

**Expected Output:**
```
✓ Database initialized successfully!
✓ Created 9 employees across 4 teams
✓ Created 10 tickets
✓ Total records: 19
```

---

## Step 10: Verify with SSMS

1. Open SSMS
2. Connect to: `localhost`
3. Expand "Databases" → "IT_Ops_Performance"
4. Expand "Tables"

**You should see:**
- `dim_employee` (9 rows)
- `dim_ticket` (10 rows)
- `fact_tickets_daily` (may be empty or populated)

---

## Step 11: Start Application with SQL Server

```powershell
# Terminal 1 - Backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 - Frontend
cd web
python -m http.server 8080
```

Open: http://localhost:8080

**Dashboard will now display data from SQL Server!**

---

## Step 12: Verify Connection

```powershell
# Test all connections
python scripts/test_connections.py

# Monitor performance
python scripts/performance_monitor.py
```

---

## Troubleshooting

### "ODBC Driver 17 for SQL Server" not found

```powershell
# Install ODBC driver
winget install Microsoft.ODBCDriver17forSQLServer

# Or download manually:
# https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
```

### "Login failed for user 'SA'"

- Verify SA password matches in `.env`
- Check SQL Server is running: `Get-Service -Name "MSSQLSERVER"`
- Verify SA account is enabled in SSMS

### "Server does not exist or access denied"

```powershell
# Try different server names
# localhost
# 127.0.0.1
# .\SQLEXPRESS (for Express Edition)
# (local)
```

### Cannot connect to port 1433

```powershell
# Check if SQL Server is listening on port 1433
netstat -an | Select-String "1433"

# Check SQL Server service status
Get-Service -Name "MSSQLSERVER"
```

---

## Next Steps

1. ✅ Download & install SQL Server Express
2. ✅ Install SSMS
3. ✅ Install ODBC Driver 17
4. ✅ Update `.env` with SQL Server connection string
5. ✅ Run `python scripts/init_db.py`
6. ✅ Restart application servers
7. ✅ Access dashboard at http://localhost:8080

---

## Performance Comparison

| Aspect | SQLite | SQL Server |
|--------|--------|-----------|
| **Setup Time** | 1 min | 15 min |
| **Concurrent Users** | 1 writer | 100+ |
| **Query Performance** | Good | Excellent |
| **Admin Tools** | Command-line | SSMS GUI |
| **Cost** | Free | Free (Express) |
| **Scalability** | Limited | Excellent |

**Recommendation:** SQL Server Express for production.

---

## SQL Server Express Specifications

- **Max Database Size:** 10 GB
- **Max CPU:** 1 (single-core licensing)
- **Max RAM:** Unlimited
- **Cost:** FREE
- **Support:** Community support

---

## Installation Checklist

- [ ] SQL Server Express downloaded and installed
- [ ] SSMS downloaded and installed
- [ ] ODBC Driver 17 installed
- [ ] Database `IT_Ops_Performance` created
- [ ] `.env` updated with connection string
- [ ] `python scripts/init_db.py` executed successfully
- [ ] `python scripts/test_connections.py` passes
- [ ] Dashboard displays data from SQL Server
- [ ] Performance metrics acceptable

---

**Resources:**
- SQL Server Express: https://www.microsoft.com/en-us/sql-server/sql-server-downloads
- SSMS: https://learn.microsoft.com/en-us/sql/ssms/download-sql-server-management-studio-ssms
- ODBC Driver: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
- Connection Strings: https://www.connectionstrings.com/sql-server/

**Support:** See SQLSERVER_SETUP.md for Docker alternative (requires Docker installation)
