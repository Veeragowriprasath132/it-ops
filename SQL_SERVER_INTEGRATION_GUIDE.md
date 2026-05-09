# SQL Server Integration Guide

## Overview
This guide walks through setting up Microsoft SQL Server for the IT Ops Dashboard real-time application.

---

## Option 1: SQL Server Local Installation (Windows)

### Step 1: Download SQL Server Express (Free)
1. Visit: https://www.microsoft.com/en-us/sql-server/sql-server-downloads
2. Download **SQL Server 2022 Express Edition** (free, up to 10GB database)
3. Run installer `SQLEXPR_x64_ENU.exe`

### Step 2: Installation Setup
- **Feature Selection**: Check "Database Engine Services"
- **Instance Configuration**: 
  - Named Instance: `SQLEXPRESS` (default)
  - Or use default instance
- **Server Configuration**:
  - Authentication Mode: **Mixed Mode** (SQL Server + Windows)
  - SA Password: `SetPassword123!` (change to your preference)
- **Install SQL Server Management Studio (SSMS)**
  - Download from: https://aka.ms/ssmsfullsetup
  - Use for visual database management

### Step 3: Start SQL Server Service
```powershell
# Start SQL Server
Start-Service "MSSQL$SQLEXPRESS"

# Verify running
Get-Service "MSSQL$SQLEXPRESS" | Select Status
```

### Step 4: Create Database
Open **SQL Server Management Studio (SSMS)**:

```sql
-- Create database
CREATE DATABASE IT_Ops_Performance;

-- Verify creation
SELECT name FROM sys.databases WHERE name = 'IT_Ops_Performance';
```

---

## Option 2: Docker SQL Server (Easier Setup)

### Step 1: Install Docker Desktop
Download from: https://www.docker.com/products/docker-desktop

### Step 2: Pull SQL Server Image
```powershell
docker pull mcr.microsoft.com/mssql/server:2022-latest
```

### Step 3: Run SQL Server Container
```powershell
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=SetPassword123!" `
    -p 1433:1433 `
    --name sql-server-2022 `
    -d mcr.microsoft.com/mssql/server:2022-latest
```

### Step 4: Verify Container
```powershell
docker ps | grep sql-server-2022

# Or check logs
docker logs sql-server-2022
```

---

## Step 5: Update Configuration

### Edit `.env` file:
```dotenv
DATABASE_URL=mssql+pyodbc://SA:SetPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

**Connection String Breakdown:**
- `mssql+pyodbc://` - Driver protocol
- `SA` - SQL Server admin user
- `SetPassword123!` - Your SA password
- `localhost:1433` - Server and port (1433 is default SQL Server port)
- `IT_Ops_Performance` - Database name
- `driver=ODBC+Driver+17+for+SQL+Server` - ODBC driver version

---

## Step 6: Install Required Python Packages

```powershell
# Activate virtual environment
& .venv\Scripts\Activate.ps1

# Install SQL Server drivers
pip install pyodbc
pip install sqlalchemy

# Verify installation
python -c "import pyodbc; print('pyodbc installed ✓')"
```

---

## Step 7: Run Database Initialization

```powershell
# Activate environment
& .venv\Scripts\Activate.ps1

# Run your app (will auto-create tables)
python -m app.main

# Or use initialization script if available
python scripts/init_db.py
```

---

## Step 8: Verify Connection

### Option A: Using Python
```powershell
python -c "
from app.config import settings
from sqlalchemy import create_engine, text
try:
    engine = create_engine(settings.database_url)
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1'))
        print('✓ SQL Server connected successfully!')
except Exception as e:
    print(f'✗ Connection failed: {e}')
"
```

### Option B: Using SSMS (GUI)
1. Open SQL Server Management Studio
2. Connect to: `localhost\SQLEXPRESS` (or `.` for default)
3. Authentication: SQL Server Authentication
4. Login: `SA` / `SetPassword123!`
5. Should see `IT_Ops_Performance` database

### Option C: Using sqlcmd (Command Line)
```powershell
sqlcmd -S localhost\SQLEXPRESS -U SA -P SetPassword123! -Q "SELECT name FROM sys.databases"
```

---

## Step 9: Start Your Application

```powershell
# Terminal 1: Start Backend
& .venv\Scripts\Activate.ps1
python -m app.main

# Terminal 2: Start Frontend
cd web
python -m http.server 8080

# Terminal 3: Monitor Database (Optional)
python scripts/monitor_db_realtime.py
```

---

## Common Issues & Solutions

### Issue 1: "ODBC Driver 17 for SQL Server not found"

**Solution:**
Download and install: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

```powershell
# List installed ODBC drivers
Get-OdbcDriver -Platform 64-bit
```

### Issue 2: "Cannot connect to localhost:1433"

**Check if SQL Server is running:**
```powershell
Get-Service "MSSQL$SQLEXPRESS" | Select Status

# Start if stopped
Start-Service "MSSQL$SQLEXPRESS"
```

### Issue 3: "Login failed for user 'SA'"

**Verify credentials in .env:**
```
DATABASE_URL=mssql+pyodbc://SA:YourPassword@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

### Issue 4: "Database does not exist"

**Create it manually in SSMS:**
```sql
CREATE DATABASE IT_Ops_Performance;
```

---

## Database Schema

The application will auto-create these tables:

```sql
-- Tickets table
CREATE TABLE dim_ticket (
    ticket_id VARCHAR(50) PRIMARY KEY,
    title VARCHAR(255),
    priority VARCHAR(50),
    team VARCHAR(100),
    category VARCHAR(100),
    status VARCHAR(50),
    created_at DATETIME,
    updated_at DATETIME,
    source_system VARCHAR(100)
);

-- Employees table
CREATE TABLE employee (
    employee_id INT PRIMARY KEY,
    name VARCHAR(255),
    email VARCHAR(255),
    department VARCHAR(100),
    role VARCHAR(100)
);

-- Other operational tables (auto-created by SQLAlchemy)
```

---

## Connection Pooling Configuration

For better performance with SQL Server:

**.env advanced options:**
```dotenv
# Add connection pool settings
DATABASE_URL=mssql+pyodbc://SA:SetPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20
DATABASE_POOL_RECYCLE=3600
```

**app/db.py update:**
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    settings.database_url,
    echo=False,
    future=True,
    pool_size=10,           # Connections in pool
    max_overflow=20,        # Additional connections allowed
    pool_recycle=3600,      # Recycle connections after 1 hour
    pool_pre_ping=True      # Test connections before using
)
```

---

## Performance Monitoring

### Check SQL Server Activity
```sql
-- Active connections
SELECT * FROM sys.dm_exec_sessions WHERE status = 'running';

-- Database size
SELECT 
    name,
    (size * 8 / 1024) as size_mb
FROM sys.master_files 
WHERE database_id = DB_ID('IT_Ops_Performance');

-- Table sizes
SELECT 
    t.NAME AS TableName,
    SUM(p.rows) AS RowCounts,
    SUM(a.total_pages) * 8 / 1024 AS TotalSpace_MB
FROM sys.tables t
INNER JOIN sys.indexes i ON t.object_id = i.object_id
INNER JOIN sys.partitions p ON i.object_id = p.object_id AND i.index_id = p.index_id
INNER JOIN sys.allocation_units a ON p.partition_id = a.container_id
WHERE SCHEMA_NAME(t.schema_id) = 'dbo'
GROUP BY t.NAME;
```

---

## Backup & Recovery

### Create Database Backup
```sql
BACKUP DATABASE IT_Ops_Performance 
TO DISK = 'C:\backups\IT_Ops_Performance.bak';
```

### Restore from Backup
```sql
RESTORE DATABASE IT_Ops_Performance 
FROM DISK = 'C:\backups\IT_Ops_Performance.bak';
```

---

## Next Steps

1. ✓ Install SQL Server (Option 1 or 2)
2. ✓ Update `.env` with connection string
3. ✓ Install Python packages (`pyodbc`, `sqlalchemy`)
4. ✓ Verify connection
5. ✓ Start application
6. ✓ Create test tickets
7. ✓ Monitor in SSMS

---

## Additional Resources

- **SQL Server Docs**: https://learn.microsoft.com/en-us/sql/sql-server/
- **SSMS Download**: https://aka.ms/ssmsfullsetup
- **SQLAlchemy SQL Server**: https://docs.sqlalchemy.org/en/20/dialects/mssql.html
- **Connection Strings**: https://www.connectionstrings.com/sql-server/

