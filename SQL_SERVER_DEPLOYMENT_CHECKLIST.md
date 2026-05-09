# ✅ SQL Server Deployment Checklist

Complete this checklist to deploy the IT Ops Dashboard to SQL Server.

## 📋 Pre-Deployment Requirements

### Infrastructure
- [ ] Windows Server or Windows 10/11
- [ ] 4GB RAM minimum
- [ ] 50GB disk space
- [ ] Internet connection (for downloads)

### Required Software
- [ ] Python 3.13+ installed
- [ ] SQL Server Express or higher installed
- [ ] ODBC Driver 17 for SQL Server installed
- [ ] SQL Server Management Studio (SSMS) installed (optional but recommended)

---

## 🚀 Deployment Steps

### Step 1: Verify SQL Server Installation

```powershell
# Check if SQL Server is installed and running
Get-Service -Name "MSSQLSERVER" -ErrorAction SilentlyContinue
Get-Service -Name "MSSQL$SQLEXPRESS" -ErrorAction SilentlyContinue
```

**Expected Output:** `Running`

If not running, start it:
```powershell
Start-Service -Name "MSSQLSERVER"
# Or for Express:
Start-Service -Name "MSSQL$SQLEXPRESS"
```

- [ ] SQL Server service is running

---

### Step 2: Verify ODBC Driver Installation

```powershell
# Check if ODBC Driver 17 is installed
Get-OdbcDriver | Select-Object Name
```

**Look for:** `ODBC Driver 17 for SQL Server`

If not found, install it:
```powershell
winget install Microsoft.ODBCDriver17forSQLServer
```

Or download from: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

- [ ] ODBC Driver 17 is installed

---

### Step 3: Create Database (if using SSMS)

Open SSMS:
1. Connect to `localhost` (or `.\SQLEXPRESS`)
2. Right-click "Databases" → "New Database..."
3. Name: `IT_Ops_Performance`
4. Click OK

Or via SQL Server Management Studio Query:
```sql
CREATE DATABASE IT_Ops_Performance;
```

- [ ] Database `IT_Ops_Performance` created

---

### Step 4: Configure Application

Navigate to project directory:
```powershell
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights
```

Activate virtual environment:
```powershell
.\venv\Scripts\Activate.ps1
```

- [ ] Virtual environment activated

---

### Step 5: Run SQL Server Configuration Assistant

This tool will automatically detect your SQL Server and generate the correct connection string:

```powershell
python scripts/configure_sqlserver.py
```

**Expected Output:**
```
✓ ODBC Driver 17 found
✓ SQL Server service running
✓ Connected to localhost
📝 Generated Connection String: mssql+pyodbc://SA:...
```

- [ ] Configuration assistant ran successfully

---

### Step 6: Update .env File

Edit `.env` and update the `DATABASE_URL` with the connection string generated above:

```env
DATABASE_URL=mssql+pyodbc://SA:YourPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

**Options for server name:**
- `localhost` (most common)
- `127.0.0.1`
- `(local)`
- `.` (current machine)
- `.\SQLEXPRESS` (if using Express Edition)

**Password:** Should match your SQL Server SA account password

- [ ] .env updated with SQL Server connection string

---

### Step 7: Initialize Database with Sample Data

```powershell
python scripts/init_db.py
```

**Expected Output:**
```
✓ Database initialized successfully!
✓ Created 9 employees across 4 teams
✓ Created 10 tickets
✓ Total records: 19
```

- [ ] Database initialization successful

---

### Step 8: Test Connection

```powershell
python scripts/test_connections.py
```

**Expected Output:**
```
🟦 Testing SQL Server Connection...
✓ SQL Server connection successful!

✓ App Database
✓ API Endpoints
```

- [ ] Connection tests passed

---

### Step 9: Start Application Servers

**Terminal 1 - Start FastAPI Backend:**
```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

- [ ] Backend server started successfully

---

**Terminal 2 - Start Web Frontend:**
```powershell
cd web
python -m http.server 8080
```

**Expected Output:**
```
Serving HTTP on :: port 8080 (http://[::]:8080/) ...
```

- [ ] Frontend server started successfully

---

### Step 10: Access Dashboard

Open browser and navigate to:
```
http://localhost:8080
```

**Verify:**
- Dashboard loads without errors
- KPI cards display with data from SQL Server
- Team Performance tab shows 9 employees
- Tickets tab shows 10 tickets
- Charts render correctly

- [ ] Dashboard displays correctly with SQL Server data

---

### Step 11: Verify Data in SSMS (Optional)

Open SSMS and verify data:

1. Connect to `localhost`
2. Expand "Databases" → "IT_Ops_Performance"
3. Expand "Tables"
4. Right-click `dim_employee` → "View Top 1000 Rows"

**Should see:** 9 employee records

Same for `dim_ticket`: Should see 10 records

- [ ] Data verified in SSMS

---

### Step 12: Monitor Performance

```powershell
python scripts/performance_monitor.py
```

**Expected Output:**
```
⚡ Performance Monitor - IT Ops Dashboard
✓ SQL Server Connection... <100ms
✓ Database queries... <50ms
✓ API Endpoints... 100-200ms
✓ Frontend Load... 300-500ms
```

- [ ] Performance is acceptable

---

## ✨ Post-Deployment

### Daily Checks
- [ ] SQL Server service is running
- [ ] Application servers are running
- [ ] Dashboard is accessible at http://localhost:8080
- [ ] Data loads correctly

### Weekly Tasks
- [ ] Review performance metrics
- [ ] Check database size
- [ ] Verify backups (if configured)

### Backup Configuration (Recommended)

Create a backup job in SQL Server:

```sql
-- Create backup folder first
BACKUP DATABASE [IT_Ops_Performance]
TO DISK = N'C:\Backups\IT_Ops_Performance.bak'
WITH INIT, COMPRESSION, STATS = 10
GO
```

Or use SSMS:
1. Right-click database → Tasks → Back Up...
2. Destination: Choose backup location
3. Click OK

- [ ] Backup job configured

---

## 🔒 Security Recommendations

### Change SA Password (Important!)

```sql
-- In SSMS Query Editor
ALTER LOGIN SA WITH PASSWORD = 'YourNewSecurePassword123!'
```

Then update `.env`:
```env
DATABASE_URL=mssql+pyodbc://SA:YourNewSecurePassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

- [ ] SA password changed from default

### Disable SA Account (Advanced)

For production:
```sql
ALTER LOGIN SA DISABLE
```

Create a dedicated application user instead.

---

## ⚠️ Troubleshooting

### Issue: "Login failed for user 'SA'"

**Solution:**
1. Verify password in `.env` matches SA password
2. Reset SA password in SSMS:
   - Right-click SA → Properties → General → Password
3. Update `.env` with new password

### Issue: "Server does not exist or access denied"

**Solution:**
1. Verify SQL Server service is running
2. Try different server names: `localhost`, `127.0.0.1`, `(local)`, `.`
3. Check SQL Server is listening on port 1433:
   ```powershell
   netstat -an | Select-String "1433"
   ```

### Issue: "ODBC Driver 17 not found"

**Solution:**
```powershell
winget install Microsoft.ODBCDriver17forSQLServer
# Or download manually
```

### Issue: "Database 'IT_Ops_Performance' does not exist"

**Solution:**
1. Create via SSMS or SQL script
2. Or let init_db.py create it automatically

---

## 📊 Performance Baseline

After deployment, you should see:

| Metric | Expected |
|--------|----------|
| API Response | <100ms |
| Dashboard Load | 500-1000ms |
| Database Query | <50ms |
| Concurrent Users | 50-100 |

Run `python scripts/performance_monitor.py` to verify.

---

## 🎓 Next Steps

After successful deployment:

1. **Backup Database** - Configure regular backups
2. **Monitor Performance** - Set up performance tracking
3. **Add Users** - Create additional database users if needed
4. **Configure Power BI** - Follow POWERBI_SETUP.md for analytics
5. **Automate Operations** - Set up scheduled jobs if needed

---

## 📞 Support Resources

- **SQL Server Express:** https://www.microsoft.com/en-us/sql-server/sql-server-downloads
- **SSMS:** https://learn.microsoft.com/en-us/sql/ssms/download-sql-server-management-studio-ssms
- **ODBC Driver:** https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
- **Connection Strings:** https://www.connectionstrings.com/sql-server/
- **SQL Server Docs:** https://learn.microsoft.com/en-us/sql/

---

## ✅ Deployment Complete!

Once all checkboxes are marked, your IT Ops Dashboard is successfully deployed on SQL Server.

**Dashboard URL:** http://localhost:8080
**API Documentation:** http://localhost:8000/docs
**SQL Server:** localhost (SSMS)

Congratulations! 🎉
