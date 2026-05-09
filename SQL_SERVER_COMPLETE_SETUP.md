# SQL Server Migration Guide - Complete Setup

## Quick Summary

You're migrating from **SQLite** → **SQL Server** for better performance, scalability, and enterprise features.

| Feature | SQLite | SQL Server |
|---------|--------|-----------|
| **Setup** | No installation needed | Requires installation or Docker |
| **Scalability** | Single file, limited users | Handles thousands of users |
| **Performance** | Good for small datasets | Optimized for large datasets |
| **Backup** | File-based | Enterprise backup tools |
| **Monitoring** | Basic | Advanced monitoring available |
| **Cost** | Free | Express: Free, Standard/Enterprise: Paid |

---

## Fast Track Setup (Choose One)

### 🚀 **Option A: Docker SQL Server (Easiest - 5 minutes)**

```powershell
# 1. Install Docker Desktop (if not already installed)
# Download: https://www.docker.com/products/docker-desktop

# 2. Pull SQL Server image
docker pull mcr.microsoft.com/mssql/server:2022-latest

# 3. Run container
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=SetPassword123!" `
    -p 1433:1433 `
    --name sql-server-2022 `
    -d mcr.microsoft.com/mssql/server:2022-latest

# 4. Verify (wait 30-60 seconds)
docker logs sql-server-2022

# 5. Create database
docker exec -it sql-server-2022 /opt/mssql-tools/bin/sqlcmd `
    -S localhost -U SA -P SetPassword123! `
    -Q "CREATE DATABASE IT_Ops_Performance;"

# 6. Update .env
# Change: DATABASE_URL=mssql+pyodbc://SA:SetPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

**Pros:** No Windows installation needed, portable, repeatable
**Cons:** Requires Docker Desktop

---

### 📦 **Option B: Local SQL Server (Windows - 15 minutes)**

```powershell
# 1. Download SQL Server Express
# Visit: https://www.microsoft.com/en-us/sql-server/sql-server-downloads
# Download: SQL Server 2022 Express Edition

# 2. Run installer (SQLEXPR_x64_ENU.exe)
# - Select: Database Engine Services
# - Instance Name: SQLEXPRESS
# - Auth Mode: Mixed (SQL + Windows)
# - SA Password: SetPassword123!

# 3. Verify service is running
Get-Service "MSSQL$SQLEXPRESS" | Select Status

# 4. Start if stopped
Start-Service "MSSQL$SQLEXPRESS"

# 5. Install SSMS (SQL Server Management Studio)
# Download: https://aka.ms/ssmsfullsetup
# (Optional but recommended for management)

# 6. Update .env
# Change: DATABASE_URL=mssql+pyodbc://SA:SetPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

**Pros:** Native Windows installation, SSMS included, no Docker needed
**Cons:** Windows-only, larger download (~500MB)

---

### 🔧 **Option C: Existing SQL Server (Already Running)**

If you already have SQL Server installed:

```powershell
# 1. Get your connection details
#    - Host: localhost (or your server name)
#    - Port: 1433 (default)
#    - Instance: SQLEXPRESS (or your custom instance)
#    - Username: SA (or your username)
#    - Password: your_password
#    - Database: IT_Ops_Performance (create if needed)

# 2. Create database (if not exists)
sqlcmd -S localhost\SQLEXPRESS -U SA -P your_password -Q "CREATE DATABASE IT_Ops_Performance;"

# 3. Update .env with your connection string
# Format: mssql+pyodbc://USERNAME:PASSWORD@HOST:PORT/DATABASE?driver=ODBC+Driver+17+for+SQL+Server
```

---

## Step 1: Update Configuration Files

### Edit `.env` file

Open `C:\Users\2388132\Downloads\IT-p\it-ops-insights\.env`:

```dotenv
# Before (SQLite)
DATABASE_URL=sqlite:///./it_ops_insights.db

# After (SQL Server)
DATABASE_URL=mssql+pyodbc://SA:SetPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

**Connection String Components:**
```
mssql+pyodbc://    ← SQL Server + pyodbc driver
SA                 ← Username (SQL Server admin)
SetPassword123!    ← Password (your SA password)
localhost:1433     ← Host and port
IT_Ops_Performance ← Database name
driver=ODBC+Driver+17+for+SQL+Server  ← ODBC driver version
```

---

## Step 2: Install Required Python Packages

```powershell
# Navigate to project directory
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"

# Activate virtual environment
& .venv\Scripts\Activate.ps1

# Install SQL Server packages
pip install pyodbc sqlalchemy

# Verify installation
python -c "import pyodbc; print('✓ pyodbc installed')"
python -c "import sqlalchemy; print('✓ SQLAlchemy installed')"
```

---

## Step 3: Verify SQL Server Connection

### Option A: Run Verification Script

```powershell
# Activate environment
& .venv\Scripts\Activate.ps1

# Run setup script (creates tables and tests connection)
python scripts/setup_sql_server.py
```

Expected output:
```
============================================================
SQL SERVER SETUP & VERIFICATION
============================================================

✓ Checking dependencies
✓ Testing connection
✓ Creating schema
✓ Inserting sample data

SUMMARY
✓ PASS: Checking dependencies
✓ PASS: Testing connection
✓ PASS: Creating schema
✓ PASS: Inserting sample data

Result: 4/4 steps completed

✓ SQL Server is ready! Your application can now connect.
```

### Option B: Manual Test

```powershell
# Test connection with Python
python -c "
from sqlalchemy import create_engine, text
engine = create_engine('mssql+pyodbc://SA:SetPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server')
with engine.connect() as conn:
    result = conn.execute(text('SELECT 1'))
    print('✓ SQL Server connected successfully!')
"
```

### Option C: Using sqlcmd (Command Line)

```powershell
# Connect to SQL Server
sqlcmd -S localhost\SQLEXPRESS -U SA -P SetPassword123!

# Run SQL query
1> SELECT name FROM sys.databases WHERE name = 'IT_Ops_Performance'
2> GO

# Type: EXIT to quit
```

---

## Step 4: Start Your Application

### Terminal 1: Backend Service

```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
python -m app.main
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### Terminal 2: Frontend Service

```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights\web"
python -m http.server 8080
```

Expected output:
```
Serving HTTP on 0.0.0.0 port 8080 (http://0.0.0.0:8080/) ...
```

### Terminal 3: Database Monitor (Optional)

```powershell
cd "C:\Users\2388132\Downloads\IT-p\it-ops-insights"
& .venv\Scripts\Activate.ps1
python scripts/monitor_db_realtime.py
```

---

## Step 5: Test the Connection

1. **Open Dashboard:** http://localhost:8080

2. **Create a Test Ticket:**
   - Click "Create Ticket"
   - Fill in the form
   - Submit
   - Check "Monitor" terminal - should show new ticket instantly

3. **Verify in SQL Server:**

   **Using SSMS (GUI):**
   - Connect to: `localhost\SQLEXPRESS`
   - Login: `SA` / `SetPassword123!`
   - Expand: Databases → IT_Ops_Performance → Tables → dim_ticket
   - Right-click: "Select Top 1000 Rows"
   - Should see your ticket data

   **Using Command Line:**
   ```powershell
   sqlcmd -S localhost\SQLEXPRESS -U SA -P SetPassword123! -d IT_Ops_Performance
   1> SELECT * FROM dim_ticket
   2> GO
   ```

---

## Troubleshooting

### ❌ Error: "ODBC Driver 17 for SQL Server not found"

**Solution:** Install the ODBC driver
```powershell
# Download from Microsoft
# https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

# Or install via chocolatey
choco install sql-server-odbc-driver
```

### ❌ Error: "Cannot connect to localhost:1433"

**Solution:** Check if SQL Server is running
```powershell
# For local installation
Get-Service "MSSQL$SQLEXPRESS" | Select Status

# Start service if stopped
Start-Service "MSSQL$SQLEXPRESS"

# For Docker
docker ps | grep sql-server
docker logs sql-server-2022  # Check logs
```

### ❌ Error: "Login failed for user 'SA'"

**Solution:** Verify credentials
```powershell
# Check your .env file - ensure password is correct
cat .env | Select-String DATABASE_URL

# Try connecting manually
sqlcmd -S localhost\SQLEXPRESS -U SA -P your_actual_password
```

### ❌ Error: "Database IT_Ops_Performance does not exist"

**Solution:** Create the database
```powershell
# Using sqlcmd
sqlcmd -S localhost\SQLEXPRESS -U SA -P SetPassword123! -Q "CREATE DATABASE IT_Ops_Performance;"

# Or using SSMS (GUI)
# 1. Open SSMS
# 2. Connect to your server
# 3. Right-click "Databases" → New Database
# 4. Name: IT_Ops_Performance
# 5. Click OK
```

---

## Performance Tips

### Connection Pooling

Edit `app/db.py` to add connection pooling:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    settings.database_url,
    echo=False,
    future=True,
    pool_size=10,          # Default connections
    max_overflow=20,       # Additional allowed
    pool_recycle=3600,     # Recycle after 1 hour
    pool_pre_ping=True     # Test before using
)
```

### Indexes for Fast Queries

Run in SSMS:
```sql
-- Create indexes for common queries
CREATE INDEX idx_ticket_status ON dim_ticket(status);
CREATE INDEX idx_ticket_priority ON dim_ticket(priority);
CREATE INDEX idx_ticket_team ON dim_ticket(team);
CREATE INDEX idx_ticket_created ON dim_ticket(created_at);
```

---

## Backup & Recovery

### Backup Database

```sql
-- In SSMS or sqlcmd
BACKUP DATABASE IT_Ops_Performance 
TO DISK = 'C:\backups\IT_Ops_Performance.bak'
WITH INIT, COMPRESSION;
```

### Restore Database

```sql
-- In SSMS or sqlcmd
RESTORE DATABASE IT_Ops_Performance 
FROM DISK = 'C:\backups\IT_Ops_Performance.bak'
WITH REPLACE;
```

---

## Monitoring & Administration

### View Active Connections
```sql
SELECT * FROM sys.dm_exec_sessions 
WHERE database_id = DB_ID('IT_Ops_Performance');
```

### Check Database Size
```sql
SELECT 
    name,
    (size * 8 / 1024) as size_mb
FROM sys.master_files 
WHERE database_id = DB_ID('IT_Ops_Performance');
```

### Monitor Query Performance
```sql
SELECT TOP 10
    qs.total_elapsed_time / 1000 as elapsed_ms,
    qs.execution_count,
    st.text
FROM sys.dm_exec_query_stats qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) st
ORDER BY qs.total_elapsed_time DESC;
```

---

## Next Steps

✅ **Completed:**
- SQL Server installed/running
- Database created
- Python packages installed
- Configuration updated

✅ **Ready to Use:**
- Dashboard: http://localhost:8080
- Backend API: http://localhost:8000
- Monitor: Terminal 3

✅ **Coming Soon (Phase 4-5):**
- Unit testing
- Performance testing
- Production deployment
- Stakeholder demo

---

## Support Resources

- **SQL Server Docs:** https://learn.microsoft.com/en-us/sql/sql-server/
- **SSMS Download:** https://aka.ms/ssmsfullsetup
- **SQLAlchemy SQL Server:** https://docs.sqlalchemy.org/en/20/dialects/mssql.html
- **Connection Strings:** https://www.connectionstrings.com/sql-server/
- **ODBC Drivers:** https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

