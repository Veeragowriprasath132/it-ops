# 🚀 QUICK REFERENCE CARD - Real-Time Database

## ⚡ Get Started in 60 Seconds

### Open 3 PowerShell Windows

**Window 1 - Backend:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Window 2 - Frontend:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights\web
python -m http.server 8080
```

**Window 3 - Monitor:**
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python scripts/monitor_db_realtime.py
```

**Then Open Browser:**
```
http://localhost:8080
```

---

## 🎯 Test Real-Time Sync

1. Click "Create Ticket" in dashboard
2. Fill form:
   - Title: "Test Ticket"
   - Priority: High
   - Team: Backend
   - Category: Bug
3. Click "Create Ticket"
4. Watch Window 3 → Shows new ticket instantly ✨

---

## 🔍 Check Database Updates

### Option A: Monitor Script (Automatic)
Windows 3 shows live updates every 2 seconds

### Option B: DB Browser (Manual)
1. Download: https://sqlitebrowser.org/
2. Open: `C:\Users\2388132\Downloads\IT-p\it-ops-insights\it_ops_insights.db`
3. Click `dim_ticket` table
4. Press F5 to refresh
5. See new data!

### Option C: Dashboard
Refresh page or interact with dashboard

---

## 📊 Database Info

| Info | Value |
|------|-------|
| **Database** | SQLite |
| **File** | it_ops_insights.db |
| **Location** | Project root directory |
| **Size** | ~10-20 KB |
| **Tables** | 5 (dim_ticket, employee, etc.) |
| **Real-Time** | Yes ✅ |
| **Persistent** | Yes ✅ |

---

## 📋 Main Table: dim_ticket

```
ticket_id   → JIRA-0001, JIRA-0002, etc.
priority    → Low, Medium, High, Critical
team        → Backend, Frontend, DevOps, QA
status      → Open (resolved_at = NULL) or Resolved
created_at  → Timestamp
```

---

## 🔄 Data Flow

```
You create ticket in browser
    ↓
Frontend sends to API
    ↓
Backend writes to database
    ↓
Database stores data
    ↓
All 3 stay synchronized ✅
```

---

## ✅ Verification

**3-way sync test:**
- ✅ Dashboard shows ticket
- ✅ Monitor shows ticket (within 2s)
- ✅ DB Browser shows ticket (after F5)

All three the same? **Real-time sync working!** 🎉

---

## 🎯 API Endpoints (All Real-Time)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/dashboard/teams` | Get teams |
| GET | `/api/dashboard/tickets` | Get tickets |
| **POST** | **`/api/dashboard/tickets`** | **Create ticket** |
| PUT | `/api/dashboard/tickets/{id}` | Update ticket |
| GET | `/api/dashboard/kpis` | Get KPIs |

---

## 📁 Key Files

```
Database:        it_ops_insights.db
Backend Config:  app/db.py
API Endpoints:   app/routers/dashboard.py
Frontend:        web/app.js
Monitor:         scripts/monitor_db_realtime.py
```

---

## ⚙️ Configuration

**Database URL** (in `.env`):
```
DATABASE_URL=sqlite:///./it_ops_insights.db
```

**Backend Connection** (in `app/db.py`):
```python
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine)
```

---

## 🚨 Troubleshooting

| Problem | Solution |
|---------|----------|
| Port 8000 in use | Restart or `netstat -ano \| findstr :8000` |
| Database locked | Restart backend or close DB Browser |
| No tickets shown | Run `python scripts/init_db.py` |
| Monitor shows error | Check backend is running (Window 1) |
| API returns 500 | Check Window 1 for error messages |

---

## 📚 Documentation

| Guide | For |
|-------|-----|
| DATABASE_CONNECTION_COMPLETE.md | Overview |
| REALTIME_SETUP_COMPLETE.md | Detailed setup |
| VERIFY_REALTIME_DATABASE.md | Testing |
| DB_BROWSER_SETUP_GUIDE.md | Using DB Browser |
| DATABASE_REALTIME_CONNECTION.md | Technical deep dive |

---

## 💡 Remember

✅ Database is working
✅ Data is real (not dummy)
✅ Updates are real-time
✅ Data persists
✅ 3 monitoring options
✅ Fully documented

**Start using it now!** 🚀

---

## 📞 Quick Links

- Dashboard: http://localhost:8080
- API Health: http://localhost:8000/health
- Database: it_ops_insights.db
- Monitor: `python scripts/monitor_db_realtime.py`
- DB Browser: https://sqlitebrowser.org/

---

**Your real-time database is ready!** ✨
