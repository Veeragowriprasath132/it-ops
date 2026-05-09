# Quick SQL Server Setup (Windows)

## Option A: Using Docker (Easiest)

### 1. Install Docker Desktop for Windows
Download from: https://www.docker.com/products/docker-desktop

### 2. Run SQL Server Container
```powershell
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=YourPassword123!" -p 1433:1433 -d --name sqlserver mcr.microsoft.com/mssql/server:2019-latest
```

Wait 30 seconds for container to start.

### 3. Connect with SSMS
- Open SQL Server Management Studio
- Server: `localhost` or `127.0.0.1`
- Authentication: SQL Server Authentication
- Username: `SA`
- Password: `YourPassword123!`

### 4. Update .env
```env
DATABASE_URL=mssql+pyodbc://SA:YourPassword123!@localhost:1433/master?driver=ODBC+Driver+17+for+SQL+Server
```

### 5. Install Python Dependencies
```powershell
pip install pyodbc
```

---

## Option B: Local SQL Server Installation

### 1. Download SQL Server Developer Edition
https://www.microsoft.com/en-us/sql-server/sql-server-downloads

### 2. Install SQL Server
- Choose "Developer Edition"
- Default instance: `MSSQLSERVER`
- Accept defaults

### 3. Download SSMS
https://learn.microsoft.com/en-us/sql/ssms/download-sql-server-management-studio-ssms

### 4. Update .env
```env
DATABASE_URL=mssql+pyodbc://SA:YourPassword@localhost:1433/master?driver=ODBC+Driver+17+for+SQL+Server
```

---

## Verify Installation

Run this Python script:

```python
import pyodbc

try:
    conn = pyodbc.connect(
        'Driver={ODBC Driver 17 for SQL Server};'
        'Server=localhost;'
        'UID=SA;'
        'PWD=YourPassword123!;'
    )
    print("✓ SQL Server connection successful!")
    conn.close()
except Exception as e:
    print(f"✗ Connection failed: {e}")
```

---

## Initialize Database with Sample Data

```powershell
# Navigate to project directory
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Initialize database
python scripts/init_db.py
```

---

## Troubleshooting

### "ODBC Driver 17 for SQL Server" not found
```powershell
pip install pyodbc --upgrade
```

### Connection timeout
- Ensure SQL Server is running
- Check firewall settings
- Verify port 1433 is open

### Docker container not starting
```powershell
# Check logs
docker logs sqlserver

# Restart container
docker restart sqlserver
```

---

## Next Steps

1. ✓ Database is ready
2. Initialize with sample data: `python scripts/init_db.py`
3. Start the application: `python -m uvicorn app.main:app --reload`
4. Open dashboard: http://localhost:8080
5. Connect Power BI for visualizations

