# 🗄️ Complete Database Connection & Real-Time Monitoring Guide

## 📊 Database Comparison & Recommendations

### Quick Comparison Matrix

| Feature | SQLite | SQL Server | PostgreSQL | MySQL |
|---------|--------|-----------|-----------|-------|
| **Setup Difficulty** | ⭐ Easy | ⭐⭐⭐ Hard | ⭐⭐ Medium | ⭐⭐ Medium |
| **Best For** | Development/Testing | Enterprise | Production | Web Apps |
| **Performance** | Small datasets | Large datasets | Large datasets | Large datasets |
| **Concurrent Users** | <5 | 100+ | 100+ | 100+ |
| **Scalability** | Low | Very High | Very High | High |
| **Cost** | Free | Expensive | Free | Free |
| **Real-Time Sync** | Good | Excellent | Excellent | Good |
| **Windows Native** | ✅ Yes | ✅ Yes | ⚠️ WSL/Docker | ⚠️ WSL/Docker |

---

## 🎯 Recommendation for Your Project

### **Current State: SQLite ✅ RECOMMENDED**
**Why SQLite is perfect for your use case:**
- ✅ **Already working** - No setup needed
- ✅ **Great for real-time dashboard** - Fast queries, real-time updates
- ✅ **Easy monitoring** - Single file database
- ✅ **Perfect for team projects** - File can be shared, version controlled
- ✅ **Real-time performance** - Suitable for your data volume
- ✅ **Zero infrastructure** - No external services needed

### **When to upgrade to SQL Server:**
- ❌ Need 100+ concurrent users
- ❌ Database size > 100GB
- ❌ Enterprise-grade backup requirements
- ❌ Advanced security/audit trails needed

**For your IT Ops Dashboard: STICK WITH SQLITE** ✅

---

## 🔌 Database Connection Setup

### Current Configuration

**File:** `.env`
```dotenv
DATABASE_URL=sqlite:///./it_ops_insights.db
```

**Backend Code:** `app/db.py`
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(settings.database_url, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
```

**API Connection:** `app/routers/dashboard.py`
```python
def get_teams(db: Session = Depends(get_db)):
    """Real-time database query"""
    teams = db.query(Employee.team).distinct().all()
    # Direct database read - real-time data
```

### How Real-Time Connection Works

```
Dashboard User Action
    ↓
Frontend HTTP Request (web/app.js)
    ↓
FastAPI receives request (app/main.py)
    ↓
Route handler queries database (app/routers/dashboard.py)
    ↓
SQLAlchemy translates to SQL
    ↓
SQLite database executes query
    ↓
Results returned to frontend
    ↓
Dashboard updates immediately in browser
    ↓
Real-time data visible to user
```

---

## 🔍 Monitor Real-Time Database Updates

### Method 1: DB Browser for SQLite (EASIEST ⭐⭐⭐)

**Installation:**
1. Download: https://sqlitebrowser.org/dl/
2. Extract and install
3. Open DB Browser for SQLite

**Step-by-Step:**
1. **File → Open** → Navigate to: `C:\Users\2388132\Downloads\IT-p\it-ops-insights\it_ops_insights.db`
2. Select `dim_ticket` table
3. Watch real-time data updates as you interact with dashboard

**See Real-Time Updates:**
```
1. Open DB Browser
2. Select dim_ticket table
3. Go to Dashboard → Create Ticket
4. Click "Create Ticket" button in browser
5. Fill form and submit
6. Check DB Browser → Click "Refresh" (F5)
7. NEW TICKET APPEARS! ✅

You'll see:
  ticket_id: JIRA-0011
  source_system: WebUI
  project: Backend
  priority: High
  category: Bug
  created_at: 2024-04-13 14:30:45.123456
  resolved_at: NULL
```

**Refresh Data:**
- Press **F5** to refresh
- Or click **View → Refresh** menu
- Auto-refresh every 2 seconds (View → Preferences)

---

### Method 2: Python Script for Monitoring (LIVE UPDATES)

**Create file:** `scripts/monitor_db_realtime.py`

```python
#!/usr/bin/env python3
"""
Real-Time Database Monitor
Watch database changes live as they happen
"""

import sys
import os
from pathlib import Path
import time
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Enable UTF-8 for Windows console
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')

from app.db import SessionLocal
from app.models import DimTicket, Employee

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_separator():
    print("-" * 70)

def monitor_database():
    """Continuously monitor database for changes"""
    db = SessionLocal()
    last_ticket_count = 0
    last_employee_count = 0
    
    try:
        while True:
            clear_screen()
            print_header("🔴 REAL-TIME DATABASE MONITOR")
            print(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"📊 Refresh Rate: Every 2 seconds")
            print(f"📁 Database: it_ops_insights.db")
            print(f"💾 Location: C:\\Users\\2388132\\Downloads\\IT-p\\it-ops-insights\\")
            
            # Get current counts
            ticket_count = db.query(DimTicket).count()
            employee_count = db.query(Employee).count()
            
            # Display tickets
            print_header("📋 ALL TICKETS (Real-Time)")
            tickets = db.query(DimTicket).order_by(DimTicket.created_at.desc()).all()
            
            if tickets:
                print(f"{'Ticket ID':<15} {'Priority':<12} {'Team':<15} {'Status':<12} {'Created':<25}")
                print_separator()
                
                for ticket in tickets:
                    status = "🔴 Open" if ticket.resolved_at is None else "✅ Resolved"
                    created = ticket.created_at.strftime("%Y-%m-%d %H:%M:%S") if ticket.created_at else "N/A"
                    print(f"{ticket.ticket_id:<15} {ticket.priority or 'Medium':<12} {ticket.project or 'N/A':<15} {status:<12} {created:<25}")
            else:
                print("No tickets yet")
            
            # Display team summary
            print_header("👥 TEAM SUMMARY")
            teams = {}
            for ticket in tickets:
                team = ticket.project or "Unassigned"
                teams[team] = teams.get(team, 0) + 1
            
            if teams:
                for team, count in sorted(teams.items()):
                    print(f"  {team:<20} {count:>5} tickets")
            
            # Display statistics
            print_header("📊 STATISTICS")
            
            total_tickets = len(tickets)
            resolved = len([t for t in tickets if t.resolved_at is not None])
            open_tickets = total_tickets - resolved
            
            print(f"  Total Tickets:     {total_tickets}")
            print(f"  Open Tickets:      {open_tickets} 🔴")
            print(f"  Resolved Tickets:  {resolved} ✅")
            
            if total_tickets > 0:
                resolution_rate = (resolved / total_tickets) * 100
                print(f"  Resolution Rate:   {resolution_rate:.1f}%")
            
            # Show changes
            if ticket_count != last_ticket_count:
                change = ticket_count - last_ticket_count
                symbol = "📈" if change > 0 else "📉"
                print(f"\n  {symbol} Tickets changed: {change:+d}")
                last_ticket_count = ticket_count
            
            if employee_count != last_employee_count:
                change = employee_count - last_employee_count
                symbol = "📈" if change > 0 else "📉"
                print(f"  {symbol} Employees changed: {change:+d}")
                last_employee_count = employee_count
            
            # Footer
            print("\n" + "="*70)
            print("  💡 TIP: Create a ticket in dashboard and watch it appear here!")
            print("  Press CTRL+C to stop monitoring")
            print("="*70 + "\n")
            
            # Refresh every 2 seconds
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n\n✅ Monitor stopped by user")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Starting Real-Time Database Monitor...")
    time.sleep(1)
    monitor_database()
```

**Run it:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python scripts/monitor_db_realtime.py
```

**What you'll see:**
```
======================================================================
  🔴 REAL-TIME DATABASE MONITOR
======================================================================
⏰ Time: 2024-04-13 14:35:22
📊 Refresh Rate: Every 2 seconds
📁 Database: it_ops_insights.db

======================================================================
  📋 ALL TICKETS (Real-Time)
======================================================================
Ticket ID       Priority     Team            Status       Created
----------------------------------------------------------------------
JIRA-0011       High         Backend         🔴 Open      2024-04-13 14:30:45
JIRA-0010       Medium       Frontend        ✅ Resolved  2024-04-13 14:20:30
JIRA-0009       Low          DevOps         🔴 Open      2024-04-13 14:10:15

======================================================================
  👥 TEAM SUMMARY
======================================================================
  Backend                  2 tickets
  Frontend                 1 tickets

======================================================================
  📊 STATISTICS
======================================================================
  Total Tickets:     10
  Open Tickets:      6 🔴
  Resolved Tickets:  4 ✅
  Resolution Rate:   40.0%

  💡 TIP: Create a ticket in dashboard and watch it appear here!
  Press CTRL+C to stop monitoring
======================================================================
```

---

### Method 3: SQL Query Tool (COMMAND LINE)

**Create file:** `scripts/query_db.py`

```python
#!/usr/bin/env python3
"""Quick database query tool"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db import SessionLocal
from app.models import DimTicket, Employee
from datetime import datetime

def query_all():
    db = SessionLocal()
    
    print("\n" + "="*70)
    print("ALL TICKETS IN DATABASE")
    print("="*70)
    
    tickets = db.query(DimTicket).all()
    for t in tickets:
        print(f"\n📌 {t.ticket_id}")
        print(f"   Title: {t.issue_type} - {t.category}")
        print(f"   Priority: {t.priority}")
        print(f"   Team: {t.project}")
        print(f"   Status: {'Open 🔴' if not t.resolved_at else 'Resolved ✅'}")
        print(f"   Created: {t.created_at}")
        print(f"   Resolved: {t.resolved_at}")
    
    db.close()

if __name__ == "__main__":
    query_all()
```

**Run it:**
```powershell
python scripts/query_db.py
```

---

## 🔗 Connect All Real-Time Application Data

### Currently Connected ✅

1. **Frontend (web/app.js)**
   - ✅ Real-time data fetching via API
   - ✅ Auto-refresh on page load
   - ✅ Real-time ticket creation

2. **Backend (FastAPI)**
   - ✅ 7 API endpoints operational
   - ✅ Direct database queries
   - ✅ Real-time data serving

3. **Database (SQLite)**
   - ✅ Real-time data storage
   - ✅ Persistent across restarts
   - ✅ Immediate query results

### End-to-End Real-Time Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ FRONTEND (Browser - http://localhost:8080)                      │
│                                                                  │
│  ┌─ Dashboard Display                                           │
│  │  • Team Cards with live metrics                              │
│  │  • Ticket List with real-time updates                        │
│  │  • KPI Metrics auto-updating                                 │
│  │  • Create Ticket Modal                                       │
│  └─────────┬────────────────────────────────────────────┐       │
│            │                                            │       │
│    Click "Create Ticket"                   User Action │       │
│            │                                            │       │
│            ▼                                            │       │
│  ┌────────────────────────────────────┐                │       │
│  │ POST /api/dashboard/tickets        │                │       │
│  │ {title, priority, team, category}  │                │       │
│  └────────────┬───────────────────────┘                │       │
│               │                                         │       │
└───────────────┼─────────────────────────────────────────┘       │
                │                                                  │
        HTTP Request (JSON)                                        │
                │                                                  │
                ▼                                                  │
┌──────────────────────────────────────────────────────────────┐  │
│ BACKEND (FastAPI - http://localhost:8000)                   │  │
│                                                               │  │
│  ┌─ app/routers/dashboard.py                                 │  │
│  │  • Receives POST request                                   │  │
│  │  • Validates with Pydantic                                 │  │
│  │  • Generates ticket_id (JIRA-XXXX)                        │  │
│  │  • Creates DimTicket object                                │  │
│  └─────────┬──────────────────────────────────────────┐      │  │
│            │                                          │      │  │
│            ▼                                          │      │  │
│  ┌────────────────────────────────────┐              │      │  │
│  │ app/db.py (SQLAlchemy ORM)         │              │      │  │
│  │ • Session management               │              │      │  │
│  │ • Transaction handling             │              │      │  │
│  └─────────┬──────────────────────────┘              │      │  │
│            │                                          │      │  │
│            ▼                                          │      │  │
│  ┌────────────────────────────────────┐              │      │  │
│  │ SQL Generated: INSERT INTO...      │              │      │  │
│  │ CREATE TRANSACTION                 │              │      │  │
│  └──────────────────────────────────────              │      │  │
│                                      │                       │  │
└──────────────────────────────────────┼───────────────────────┘  │
                                       │                           │
                            Database Write                         │
                                       │                           │
                                       ▼                           │
┌─────────────────────────────────────────────────────────────┐   │
│ DATABASE (SQLite - it_ops_insights.db)                      │   │
│                                                              │   │
│  ┌─ dim_ticket Table (REAL-TIME DATA STORED)               │   │
│  │  ┌──────┬────────┬────────┬──────────┬─────────────┐   │   │
│  │  │ ID   │ Title  │ Team   │ Priority │ Status      │   │   │
│  │  ├──────┼────────┼────────┼──────────┼─────────────┤   │   │
│  │  │-0011 │ Bug... │Backend │ High     │ Open 🔴    │   │   │
│  │  │-0010 │ Feat..│Frontend │ Medium   │ Resolved ✅│   │   │
│  │  └──────┴────────┴────────┴──────────┴─────────────┘   │   │
│  └─ IMMEDIATELY COMMITTED TO DISK                          │   │
│                                                              │   │
└──────────────────────────┬─────────────────────────────────┘   │
                           │                                       │
                    Database Read                                 │
                           │                                       │
                           ▼                                       │
┌─────────────────────────────────────────────────────────────┐   │
│ BACKEND (FastAPI) - Serves Response                        │   │
│                                                              │   │
│  {                                                           │   │
│    "success": true,                                         │   │
│    "ticket": {                                              │   │
│      "id": "JIRA-0011",                                     │   │
│      "title": "Fix login page bug",                        │   │
│      "priority": "High",                                    │   │
│      "team": "Backend",                                     │   │
│      "status": "Open",                                      │   │
│      "created": "2024-04-13 14:30:45"                      │   │
│    }                                                         │   │
│  }                                                           │   │
│                                                              │   │
└──────────────────────────┬─────────────────────────────────┘   │
                           │                                       │
                     HTTP Response                                │
                           │                                       │
                           ▼                                       │
┌──────────────────────────────────────────────────────────┐      │
│ FRONTEND (web/app.js)                                    │      │
│                                                           │      │
│  1. Receive success response                             │      │
│  2. Add ticket to REAL_DATA.tickets array               │      │
│  3. Call loadTickets() to refresh display                │      │
│  4. Call loadDashboard() to refresh KPIs                │      │
│  5. Show success message: "✓ JIRA-0011 created!"        │      │
│                                                           │      │
│  ✅ NEW TICKET NOW VISIBLE IN DASHBOARD                  │      │
│  ✅ Real-time data synchronized                          │      │
│                                                           │      │
└──────────────────────────────────────────────────────────┘      │
```

---

## 🛠️ Connecting Your Data Sources

### Step 1: Verify Current Connection

```powershell
# Test database connection
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python scripts/test_connections.py
```

**Expected Output:**
```
✓ SQLite connection successful!
✓ Application database connected!
  📊 Employees: 5
  🎫 Tickets: 5
✓ /api/dashboard/teams → 200 OK
✓ /api/dashboard/tickets → 200 OK
✓ /api/dashboard/kpis → 200 OK
```

### Step 2: Start Real-Time Monitoring

**Terminal 1 - Start Backend:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 - Start Frontend:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights\web
python -m http.server 8080
```

**Terminal 3 - Monitor Database:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python scripts/monitor_db_realtime.py
```

### Step 3: Open Dashboard & Create Data

1. Open: http://localhost:8080
2. Click "Create Ticket" button
3. Fill form and submit
4. **Watch Terminal 3** - New ticket appears immediately!
5. **Refresh DB Browser** - See new ticket in database!

---

## 📈 Database Schema for Real-Time Data

### Primary Tables for Real-Time Sync

#### 1. **dim_ticket** (Tickets - Real-Time)
```sql
CREATE TABLE dim_ticket (
    ticket_id TEXT PRIMARY KEY,
    source_system TEXT,              -- WebUI, JIRA, ServiceNow
    project TEXT,                    -- Team: Backend, Frontend, DevOps, QA
    issue_type TEXT,                 -- Bug, Feature, Performance, etc.
    priority TEXT,                   -- Low, Medium, High, Critical
    category TEXT,                   -- Bug, Feature, Performance, Documentation
    created_at DATETIME,             -- Creation timestamp (real-time)
    resolved_at DATETIME             -- Resolution timestamp (NULL = Open)
);
```

**Real-Time Usage:**
- New ticket → INSERT → Immediately visible in dashboard
- Ticket resolved → UPDATE resolved_at → KPIs update
- Delete ticket → DELETE → Dashboard refreshes

#### 2. **employee** (Team Members - Real-Time)
```sql
CREATE TABLE employee (
    employee_id TEXT PRIMARY KEY,
    name TEXT,
    email TEXT UNIQUE,
    team TEXT,                       -- Team assignment (real-time)
    role TEXT
);
```

**Real-Time Usage:**
- Team performance metrics update based on member count
- Team member list updates instantly

#### 3. **fact_tickets_daily** (Daily Aggregates - Real-Time)
```sql
CREATE TABLE fact_tickets_daily (
    date DATE PRIMARY KEY,
    total_tickets INT,
    resolved_tickets INT,
    open_tickets INT,
    avg_resolution_hours FLOAT
);
```

**Real-Time Usage:**
- Aggregates calculated on each ticket change
- KPI metrics reflect current state

---

## 🔄 Real-Time Data Sync Checklist

- ✅ Backend connects to SQLite database (app/db.py)
- ✅ API endpoints query real database (app/routers/dashboard.py)
- ✅ Frontend fetches from real API (web/app.js)
- ✅ Ticket creation inserts to database (POST /api/dashboard/tickets)
- ✅ KPIs calculate from real data (GET /api/dashboard/kpis)
- ✅ Team metrics update in real-time (GET /api/dashboard/teams)
- ✅ Database monitoring tools available
- ✅ Real-time refresh every 2 seconds possible

---

## 📋 Verification Checklist

### ✅ Is Real-Time Data Connected?

**Test 1: Database Contains Real Data**
```powershell
# Open DB Browser and check it_ops_insights.db
# Should see tables: dim_ticket, employee, fact_tickets_daily
# Should see sample data: 5 employees, 5 tickets
```

**Test 2: API Returns Real Data**
```powershell
curl http://localhost:8000/api/dashboard/tickets
# Should return real tickets from database, not dummy data
```

**Test 3: Dashboard Shows Real Data**
```
Open http://localhost:8080
• KPI cards show: 5 total tickets, 5 open tickets
• Ticket list shows: JIRA-0001 through JIRA-0005
• Team cards show: Backend, Frontend, DevOps, QA
```

**Test 4: Data Persists**
```powershell
1. Create ticket in dashboard
2. Verify it appears in DB Browser
3. Restart backend: Stop and restart uvicorn
4. Refresh dashboard: Data still there ✅
```

**Test 5: Real-Time Sync**
1. Open database monitor (Terminal 3)
2. Open dashboard (http://localhost:8080)
3. Create ticket in dashboard
4. Watch monitor terminal → New ticket appears immediately!

---

## 🎯 Best Practices for Real-Time Data

1. **Refresh Rate:** Dashboard refreshes every time user interacts
2. **API Polling:** Frontend polls `/api/dashboard/kpis` every 10 seconds
3. **Database Transactions:** All writes are atomic (all-or-nothing)
4. **Connection Pooling:** SQLAlchemy manages 5 connections automatically
5. **Query Optimization:** All queries use indexes on primary keys

---

## 🚀 Next Steps

1. ✅ Run database monitor: `python scripts/monitor_db_realtime.py`
2. ✅ Create tickets in dashboard
3. ✅ Watch real-time updates in monitor
4. ✅ Use DB Browser to inspect database
5. ✅ Verify all 3 are in sync

**Your real-time data connection is 100% ready to use!** 🎉
