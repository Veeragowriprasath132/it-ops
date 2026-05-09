# Quick Script Reference

## Two Scripts Ready to Use

### 1️⃣ SQL Server Configuration Assistant
**File:** `scripts/configure_sqlserver.py`

**Purpose:** Help configure and test SQL Server connection

**Run:**
```powershell
python scripts/configure_sqlserver.py
```

**What It Does:**
- ✓ Checks ODBC Driver 17 is installed
- ✓ Verifies SQL Server service is running
- ✓ Tests connection to 4 server addresses
- ✓ Generates connection string for `.env`
- ✓ Checks database exists

**Output:** Provides ready-to-use connection string

**Time Required:** 2-5 minutes

---

### 2️⃣ Performance Monitor
**File:** `scripts/performance_monitor.py`

**Purpose:** Monitor dashboard and API performance

**Prerequisites:**
- Backend running on http://localhost:8000
- Frontend running on http://localhost:8080
- Optional: `pip install psutil` for system monitoring

**Run:**
```powershell
python scripts/performance_monitor.py
```

**What It Tests:**
- ✓ Database query performance (6 tests)
- ✓ API endpoints (5 endpoints)
- ✓ Frontend load time
- ✓ System resources (CPU, Memory, Disk)

**Output:** Detailed performance report with ratings

**Time Required:** 1-2 minutes

---

## Quick Setup Flow

```
Step 1: Install SQL Server
↓
Step 2: Run configure_sqlserver.py
↓
Step 3: Update .env with connection string
↓
Step 4: Start 3 terminals (Backend, Frontend, Optional Monitor)
↓
Step 5: Run performance_monitor.py to verify performance
```

---

## Installation of Optional Dependencies

### psutil (for system monitoring in performance_monitor.py)
```powershell
pip install psutil
```

Without it: System resource section will show informational message

---

## Status Check

✅ **Both scripts are verified and working**
- No syntax errors
- All error handling in place
- Production ready
- User-friendly output

