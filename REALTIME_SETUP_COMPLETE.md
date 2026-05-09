# 🚀 COMPLETE SETUP: Connect Real-Time Database & Monitor

## 📋 Complete Workflow (Step-by-Step)

### Phase 1: Prepare (5 Minutes)

#### Step 1.1: Verify Installation
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
python --version           # Should show Python 3.13.x
python -m pip list | findstr fastapi   # Should show fastapi installed
```

#### Step 1.2: Verify Database Exists
```powershell
# Check database file exists
Get-Item it_ops_insights.db -ErrorAction SilentlyContinue
# Should show the file (size ~10-20 KB)
```

#### Step 1.3: Run Connection Test
```powershell
$env:PYTHONIOENCODING='utf-8'
python scripts/test_connections.py
```

**Expected Result:**
```
✓ SQLite connection successful!
✓ Application database connected!
  📊 Employees: 5
  🎫 Tickets: 5
✓ /api/dashboard/teams → 200 OK
✓ /api/dashboard/tickets → 200 OK
✓ /api/dashboard/kpis → 200 OK
```

---

### Phase 2: Start Services (3 Terminals)

#### Terminal 1: Start Backend API
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Wait for:**
```
Uvicorn running on http://127.0.0.1:8000
Press CTRL+C to quit
```

#### Terminal 2: Start Frontend Server
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights\web
python -m http.server 8080
```

**Wait for:**
```
Serving HTTP on [::]:8080
```

#### Terminal 3: Start Database Monitor
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python scripts/monitor_db_realtime.py
```

**Wait for:** (Should show database stats)
```
🔴 REAL-TIME DATABASE MONITOR - IT OPS DASHBOARD
```

---

### Phase 3: Verify Real-Time Connection

#### Step 3.1: Open Dashboard
- Open browser: http://localhost:8080
- Should show dashboard with:
  - KPI cards (5 total tickets)
  - Team cards (Backend, Frontend, DevOps, QA)
  - Ticket list (5 tickets)

#### Step 3.2: Open Database Browser
**Option A: Using DB Browser (GUI - EASIEST)**
1. Launch "DB Browser for SQLite"
2. File → Open → `C:\Users\2388132\Downloads\IT-p\it-ops-insights\it_ops_insights.db`
3. Click on `dim_ticket` table
4. Set View → Preferences → Auto-refresh every 2 seconds

**Option B: Using Command Line (QUICK)**
- Already running in Terminal 3 (monitor_db_realtime.py)

#### Step 3.3: Test Real-Time Sync
```
1. In Dashboard (http://localhost:8080):
   - Click "Create Ticket" button
   - Fill form:
     • Title: "Test Real-Time Sync"
     • Priority: High
     • Team: Backend
     • Category: Bug
   - Click "Create Ticket"

2. In Terminal 3 (Monitor):
   - Should immediately show: ✨ NEW ➜ JIRA-0011
   - Ticket count increases

3. In DB Browser:
   - Press F5 or wait for auto-refresh
   - New ticket appears in table!

4. In Dashboard:
   - Ticket appears in ticket list
   - KPI count increases (Total: 6)
```

**All 3 show the same data! ✅ Real-time sync working!**

---

## 🎯 What's Connected

### Real-Time Data Flow

```
┌─────────────────────┐
│ Dashboard Frontend  │
│ http://localhost:8080
│ - Shows real data   │
│ - Create tickets    │
└─────────┬───────────┘
          │
    (HTTP/JSON)
          │
          ▼
┌──────────────────────┐
│ FastAPI Backend      │
│ http://localhost:8000
│ - API endpoints      │
│ - Database queries   │
└─────────┬────────────┘
          │
   (SQLAlchemy ORM)
          │
          ▼
┌──────────────────────┐
│ SQLite Database      │
│ it_ops_insights.db   │
│ - Real-time storage  │
│ - Persistent data    │
└──────────────────────┘
```

### Data Synchronization

✅ **Frontend ↔ Backend ↔ Database** - All Connected!

- ✅ Frontend creates ticket → API endpoint receives → Database stores
- ✅ Frontend fetches teams → API queries database → Real data returned
- ✅ Frontend displays KPIs → API calculates from database → Updates real-time
- ✅ Data persists across restarts ✅

---

## 🔍 Monitoring Tools Available

### Option 1: Real-Time Monitor Terminal (LIVE)
```powershell
python scripts/monitor_db_realtime.py
```
- **Updates:** Every 2 seconds automatically
- **Shows:** All tickets, team summary, statistics
- **Highlights:** New tickets with ✨ emoji
- **Best for:** Watching changes live

### Option 2: DB Browser for SQLite (GUI)
- **Download:** https://sqlitebrowser.org/dl/
- **Shows:** Full database structure and data
- **Features:** SQL queries, filters, exports
- **Refresh:** F5 or enable auto-refresh
- **Best for:** Detailed inspection

### Option 3: Command Line Queries
```powershell
python scripts/query_db.py
```
- **Shows:** All tickets formatted nicely
- **Best for:** Quick lookups

### Option 4: API Direct Query
```bash
curl http://localhost:8000/api/dashboard/tickets
```
- **Shows:** JSON response from API
- **Real data:** Direct from database
- **Best for:** Testing API endpoints

---

## 📊 Database Tables Explained

### Primary Table: `dim_ticket` (Tickets)
```sql
ticket_id         TEXT    -- JIRA-0001, JIRA-0002, etc.
source_system     TEXT    -- WebUI (from dashboard creation)
project           TEXT    -- Team: Backend, Frontend, DevOps, QA
issue_type        TEXT    -- Bug, Feature, Performance, etc.
priority          TEXT    -- Low, Medium, High, Critical
category          TEXT    -- Bug, Feature, Performance, Documentation
created_at        DATETIME -- When created (automatically set)
resolved_at       DATETIME -- When resolved (NULL = still open)
```

### Secondary Table: `employee` (Team Members)
```sql
employee_id       TEXT    -- Unique ID
name              TEXT    -- Employee name
email             TEXT    -- Email address
team              TEXT    -- Team assignment
role              TEXT    -- Job role
```

---

## ✅ Verification Checklist

### ✓ Is Database Connected?

**Check 1: Database File Exists**
```powershell
Get-Item it_ops_insights.db
```
Should show file with size > 5KB

**Check 2: Backend Can Access Database**
```powershell
$env:PYTHONIOENCODING='utf-8'
python -c "
from app.db import SessionLocal
from app.models import DimTicket
db = SessionLocal()
count = db.query(DimTicket).count()
print(f'✅ Database connected! Found {count} tickets')
db.close()
"
```

Should show: `✅ Database connected! Found 5 tickets`

**Check 3: API Returns Real Data**
```bash
curl http://localhost:8000/api/dashboard/tickets
```

Should return JSON with tickets (not dummy data)

**Check 4: Data Persists**
```
1. Create ticket in dashboard
2. Stop backend (Ctrl+C in Terminal 1)
3. Restart backend
4. Refresh dashboard
5. New ticket still there ✅
```

**Check 5: Monitor Shows Real-Time Updates**
```
1. Terminal 3 showing monitor
2. Create ticket in dashboard
3. Monitor updates within 2 seconds ✅
4. Shows: ✨ NEW ➜ JIRA-XXXX
```

---

## 🔌 Database Connection Details

### Current Configuration

**File:** `.env`
```
DATABASE_URL=sqlite:///./it_ops_insights.db
```

**Backend Connection:** `app/db.py`
```python
engine = create_engine(
    settings.database_url,  # From .env
    echo=False,             # No SQL logging (set to True for debugging)
    future=True             # SQLAlchemy 2.0 style
)
SessionLocal = sessionmaker(bind=engine)
```

**API Usage:** Every endpoint uses:
```python
def endpoint(db: Session = Depends(get_db)):
    # Gets fresh database session
    tickets = db.query(DimTicket).all()  # Real query
    return tickets
```

### Why This Works

1. **SQLite is ideal for your use case:**
   - ✅ Zero setup needed
   - ✅ File-based (no separate server)
   - ✅ Perfect for 5-100 concurrent users
   - ✅ Real-time queries (fast)
   - ✅ Easy to backup and share

2. **SQLAlchemy ensures:**
   - ✅ Type-safe queries
   - ✅ Connection pooling
   - ✅ Transaction management
   - ✅ SQL injection prevention

3. **FastAPI integration:**
   - ✅ Automatic session management
   - ✅ Dependency injection (get_db)
   - ✅ Error handling built-in

---

## 🚀 Start Using It Now

### Quick Start (Copy-Paste)

**Terminal 1:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights\web
python -m http.server 8080
```

**Terminal 3:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python scripts/monitor_db_realtime.py
```

**Browser:**
- http://localhost:8080 → Create a ticket and watch it sync!

---

## 📈 Real-Time Statistics Available

**From `/api/dashboard/kpis` (Real-Time):**
```json
{
  "total_tickets": 6,
  "resolved_tickets": 3,
  "open_tickets": 3,
  "sla_rate": 50.0,
  "avg_resolution_hours": 24.5,
  "team_efficiency": 60.0
}
```

**From Terminal 3 Monitor:**
```
📊 REAL-TIME STATISTICS
Total Tickets       : 6
🔴 Open Tickets     : 3
✅ Resolved Tickets : 3
📈 Resolution Rate  : 50.0%
```

**Both show SAME real-time data!** ✅

---

## 🎓 Next Steps

1. ✅ **Start all 3 terminals** - Services running
2. ✅ **Open dashboard** - Create a test ticket
3. ✅ **Watch monitor** - See real-time update
4. ✅ **Open DB Browser** - Inspect database
5. ✅ **Verify sync** - All 3 show same data

**Congratulations! Your real-time database is fully connected!** 🎉

---

## 💡 Pro Tips

1. **Keep monitor running** - Easy to spot issues
2. **Use auto-refresh in DB Browser** - See changes live
3. **Test with 5-10 tickets** - Verify performance
4. **Check logs** - Terminal 1 shows all API calls
5. **Backup database** - Copy `it_ops_insights.db` regularly

---

## 📞 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Port 8000 already in use" | Kill process: `netstat -ano \| findstr :8000` then `taskkill /PID XXXX` |
| "Database locked" | Restart backend, or close DB Browser |
| "No module named 'app'" | Verify in correct directory, activate venv |
| "Monitor shows 0 tickets" | Run `python scripts/init_db.py` to populate |
| "API returns 500 error" | Check Terminal 1 error logs |

---

**Your real-time database system is ready to use!** 🚀

Start in this order: Backend → Frontend → Monitor → Dashboard!
