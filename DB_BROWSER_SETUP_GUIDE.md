# 🗄️ Database Browser Setup Guide - View & Monitor Real-Time Data

## What is DB Browser for SQLite?

**DB Browser for SQLite** is a free, visual tool to inspect, modify, and monitor SQLite databases in real-time.

Perfect for:
- ✅ Viewing all database tables
- ✅ Watching real-time data updates
- ✅ Running SQL queries
- ✅ Verifying data persistence
- ✅ Understanding database schema

---

## 📥 Installation (2 Minutes)

### Step 1: Download
Go to: https://sqlitebrowser.org/dl/

**For Windows (Recommended):**
- Click "DB Browser for SQLite - Standard installer for Windows"
- File: `DB.Browser.for.SQLite-3.12.2-win64.msi` (or latest version)

### Step 2: Install
1. Double-click the downloaded `.msi` file
2. Click "Next" → "Next" → "Install"
3. Wait for installation to complete
4. Click "Finish"

### Step 3: Verify Installation
- Search for "DB Browser" in Windows Start menu
- Should appear in results ✅

---

## 🚀 Open Your Database (5 Steps)

### Step 1: Launch DB Browser
Click Start menu → Search "DB Browser for SQLite" → Launch

### Step 2: Open Database File
1. Go to **File** → **Open Database**
2. Navigate to: `C:\Users\2388132\Downloads\IT-p\it-ops-insights\`
3. Select: `it_ops_insights.db`
4. Click "Open"

### Step 3: View Database Structure
Left sidebar shows all tables:
- ✅ `dim_ticket` - Main tickets table
- ✅ `employee` - Team members
- ✅ `dim_employee` - Employee master data
- ✅ `ticket` - Ticket operational data
- ✅ `fact_tickets_daily` - Daily aggregates

### Step 4: View Table Data
Click on `dim_ticket` table → You'll see:

| Column | Example Value |
|--------|---------------|
| ticket_id | JIRA-0001 |
| source_system | WebUI |
| project | Backend |
| issue_type | Bug |
| priority | High |
| category | Bug |
| created_at | 2024-04-13 14:30:45 |
| resolved_at | NULL |

### Step 5: Watch Real-Time Updates
**With dashboard open:**
1. In browser: Create a new ticket
2. In DB Browser: Press **F5** or click **View** → **Refresh**
3. **NEW TICKET APPEARS!** ✨

---

## 👀 Monitor Real-Time Updates

### Automatic Refresh (Best Method)

1. **View** → **Preferences**
2. Go to **Data Browser** tab
3. Check: "Auto-refresh table view every 2 seconds"
4. Click "OK"

Now the database view will refresh automatically! Just watch as new data appears.

---

## 🔍 Using DB Browser - Common Tasks

### Task 1: View All Tickets
```
1. Click "dim_ticket" table in left sidebar
2. Main panel shows all tickets with columns
3. Scroll right to see all fields
4. Click on any row to expand details
```

**You'll see:**
```
JIRA-0001 | WebUI | Backend | Bug | High | Bug | 2024-04-13 14:30:45 | NULL
JIRA-0002 | WebUI | Frontend | Feature | Medium | Feature | 2024-04-13 14:35:20 | NULL
```

### Task 2: Check Specific Team's Tickets
```
1. Click "Browse Data" tab (if not already selected)
2. Filter box at bottom
3. Type in filter: project = 'Backend'
4. Press Enter
5. Only Backend team tickets shown
```

### Task 3: Find Open vs Resolved Tickets
```
1. Use filter box at bottom
2. Filter: resolved_at IS NULL (shows open tickets)
3. Or filter: resolved_at IS NOT NULL (shows resolved)
4. See in real-time how many are open
```

### Task 4: Run Custom SQL Query
```
1. Click "Execute SQL" tab
2. Enter SQL query:

SELECT COUNT(*) as open_count FROM dim_ticket WHERE resolved_at IS NULL;

3. Click "Execute"
4. See result: How many tickets are currently open
```

### Task 5: Export Data
```
1. Right-click on dim_ticket table
2. Select "Export table"
3. Choose format: CSV, JSON, SQL, etc.
4. Save and share with team
```

---

## 📊 Database Schema in DB Browser

### View Complete Schema
1. Click **Database Structure** tab (left side)
2. Expand each table to see columns
3. View data types, constraints, indexes

Example for `dim_ticket`:
```
Table: dim_ticket
├── ticket_id (TEXT, Primary Key)
├── source_system (TEXT)
├── project (TEXT)
├── issue_type (TEXT)
├── priority (TEXT)
├── category (TEXT)
├── created_at (DATETIME)
└── resolved_at (DATETIME)
```

---

## 🔄 Live Monitoring Setup (Professional)

### Create Live Dashboard

**Setup:**
1. Open DB Browser
2. Open `it_ops_insights.db`
3. Click "Execute SQL" tab
4. Create custom monitoring queries:

```sql
-- Query 1: Count by Priority
SELECT priority, COUNT(*) as count FROM dim_ticket GROUP BY priority;

-- Query 2: Count by Team
SELECT project as team, COUNT(*) as count FROM dim_ticket GROUP BY project;

-- Query 3: Resolution Rate
SELECT 
  COUNT(*) as total,
  SUM(CASE WHEN resolved_at IS NULL THEN 1 ELSE 0 END) as open,
  SUM(CASE WHEN resolved_at IS NOT NULL THEN 1 ELSE 0 END) as resolved,
  ROUND(SUM(CASE WHEN resolved_at IS NOT NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) as resolution_rate
FROM dim_ticket;

-- Query 4: Most Recent Tickets
SELECT ticket_id, priority, project, status, created_at 
FROM (
  SELECT ticket_id, priority, project, 
         CASE WHEN resolved_at IS NULL THEN 'Open' ELSE 'Resolved' END as status,
         created_at 
  FROM dim_ticket 
  ORDER BY created_at DESC 
  LIMIT 5
);
```

**How to Monitor:**
1. Execute any query
2. Note the result
3. Go back to Dashboard → Create Ticket
4. Return to DB Browser → Click "Execute" again
5. **See the numbers update in real-time!**

---

## 🎯 Verification Checklist

Use DB Browser to verify:

✅ **Database exists and is accessible**
```
File opens without errors
Tables appear in sidebar
```

✅ **Real-time data is stored**
```
dim_ticket table has 5+ rows
employee table has 4+ rows
Data has recent timestamps
```

✅ **Real-time sync works**
```
1. Note current ticket count
2. Create ticket in dashboard
3. Hit F5 in DB Browser
4. Count increased ✅
```

✅ **Data types are correct**
```
created_at is DATETIME format
resolved_at is DATETIME (NULL if open)
priority matches our schema
```

✅ **Relationships are intact**
```
project column matches employee teams
All ticket_ids are unique
No NULL values in required fields
```

---

## 🛠️ Troubleshooting

### Problem: "Database is locked"
**Solution:**
- Close DB Browser and reopen
- Or restart backend (FastAPI)
- SQLite allows limited concurrent access

### Problem: "File not found"
**Solution:**
- Verify path: `C:\Users\2388132\Downloads\IT-p\it-ops-insights\it_ops_insights.db`
- Make sure backend has run at least once (creates database)
- Run: `python scripts/init_db.py`

### Problem: "Data not updating after refresh"
**Solution:**
- Enable auto-refresh: View → Preferences → Auto-refresh
- Or press F5 manually
- Verify backend is running (http://localhost:8000/health)

### Problem: "Can't see new ticket I just created"
**Solution:**
1. Verify backend is running
2. Check browser console (F12) for errors
3. Make sure POST request succeeded
4. Refresh DB Browser (F5)
5. Check if ticket appears now

### Problem: SQL queries return "Error"
**Solution:**
- Check SQL syntax is correct
- Make sure table name is exact (dim_ticket, not dim_tickets)
- Table names are case-sensitive

---

## 📈 Advanced Monitoring

### Setup Multi-Window Monitoring

**Best Workflow:**
1. **Window 1:** Dashboard (http://localhost:8080)
2. **Window 2:** DB Browser (monitoring database)
3. **Window 3:** Terminal (running monitor: `python scripts/monitor_db_realtime.py`)

**Flow:**
```
Create Ticket (Window 1)
    ↓ (Automatic in 2 seconds)
Monitor Script Updates (Window 3)
    ↓ (After refresh F5)
DB Browser Shows New Data (Window 2)
```

---

## 🎓 Learn More About DB Browser

### Official Resources
- Website: https://sqlitebrowser.org/
- Documentation: https://sqlitebrowser.org/help/
- GitHub: https://github.com/sqlitebrowser/sqlitebrowser

### Features We're Using
- ✅ Browse tables and data
- ✅ View database schema
- ✅ Execute SQL queries
- ✅ Export data
- ✅ Create backups
- ✅ Monitor in real-time

---

## 🚀 Quick Start (Copy-Paste)

**After installing DB Browser, do this:**

1. Launch DB Browser
2. File → Open → Navigate to: `C:\Users\2388132\Downloads\IT-p\it-ops-insights\it_ops_insights.db`
3. Click on `dim_ticket` table
4. Press F5 (or View → Refresh)
5. **See all real-time ticket data!**

**To create test data:**
1. Open browser → http://localhost:8080
2. Click "Create Ticket" button
3. Fill form and submit
4. Go back to DB Browser
5. Press F5 → **New ticket appears!** ✨

---

## 💡 Pro Tips

1. **Keep DB Browser open** - Easy to check anytime
2. **Enable auto-refresh** - Watch data change automatically
3. **Save queries** - Can run same queries repeatedly
4. **Export before deployment** - Backup important data
5. **Use filters** - Quickly find specific tickets

---

**Your real-time database is fully connected and monitored!** 🎉

Next step: Use DB Browser + Monitor Script to verify real-time sync working perfectly!
