# 🚀 Getting Started - IT Ops Performance Insights

Complete guide to set up and run the IT Operations Performance Insights Dashboard with real-time database integration.

## 📋 Quick Start (5 Minutes)

### 1. Prerequisites
- Python 3.13+
- Git
- Your preferred database (SQLite included, SQL Server recommended)

### 2. Project Setup

```powershell
# Navigate to project directory
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 3. Initialize Database

```powershell
# Populate with sample data (9 employees, 10 tickets)
python scripts/init_db.py
```

**Expected Output:**
```
✓ Database initialized successfully!
✓ Created 9 employees across 4 teams
✓ Created 10 tickets
✓ Total records: 19
```

### 4. Start Application Servers

**Terminal 1 - FastAPI Backend (Port 8000):**
```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 - Web Server (Port 8080):**
```powershell
cd .\web
python -m http.server 8080
```

### 5. Access Dashboard

Open in browser: **http://localhost:8080**

---

## 🗄️ Database Options

### Option A: SQLite (Default) ✓ Already Configured

- **Best For:** Development, testing, single-user
- **Setup:** Already included in `.env`
- **File Location:** `it_ops_insights.db`
- **No Installation:** Just run `python scripts/init_db.py`

### Option B: SQL Server (Recommended for Production)

See detailed guide: [`SQLSERVER_SETUP.md`](./SQLSERVER_SETUP.md)

**Quick Docker Setup:**
```powershell
# Launch SQL Server container
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=YourPassword123!" `
  -p 1433:1433 -d mcr.microsoft.com/mssql/server:latest

# Update .env
# DATABASE_URL=mssql+pyodbc://SA:YourPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server

# Run initialization
python scripts/init_db.py
```

### Option C: PostgreSQL

See detailed guide: [`DATABASE_SETUP.md`](./DATABASE_SETUP.md)

```powershell
# Update .env
# DATABASE_URL=postgresql://user:password@localhost:5432/it_ops_performance

python scripts/init_db.py
```

---

## 🧪 Testing Connections

```powershell
# Test all database connections
python scripts/test_connections.py
```

**Output Example:**
```
🔵 Testing SQLite Connection...
✓ SQLite connection successful!

🟦 Testing SQL Server Connection...
✗ SQL Server connection failed: [not installed]

🌐 Testing API Endpoints...
✓ /api/dashboard/teams → 200 OK
✓ /api/dashboard/tickets → 200 OK
✓ /api/dashboard/kpis → 200 OK

📊 Test Summary
✓ SQLite
✗ SQL Server
✓ App Database
✓ API Endpoints

Results: 3/4 passed
```

---

## 📊 Dashboard Features

### 📈 KPI Tab
- Total tickets
- Resolved tickets
- Open tickets
- SLA compliance rate
- Average resolution time
- Team efficiency score

### 👥 Team Performance Tab
- Team overview with member counts
- Ticket statistics per team
- Success rates
- Average resolution times
- Team member details with ticket handling insights

### 🎫 Tickets Tab
- All tickets with status indicators
- Filter by status (Open, In Progress, Resolved)
- Search functionality
- Ticket details modal
- Create new ticket form

### 📋 Workload Distribution Tab
- Visual chart of tickets by team
- Member workload breakdown
- Priority distribution

### 🔗 Correlations Tab
- SLA vs Team Size correlation
- Ticket Volume vs Resolution Time

### 📊 Insights Tab
- Key performance insights
- Trend analysis
- Recommendations

---

## 🔌 API Endpoints

All endpoints return real database data or fallback to sample data:

### Teams Data
```
GET /api/dashboard/teams
```
Returns teams with member list, ticket counts, resolution stats

### Tickets Data
```
GET /api/dashboard/tickets
```
Returns all tickets with full details

### KPI Metrics
```
GET /api/dashboard/kpis
```
Returns dashboard metrics: total, resolved, open tickets, SLA rate, avg resolution time

### Team Members
```
GET /api/dashboard/team-members/{team_name}
```
Returns detailed member statistics for a specific team

### Team Performance
```
GET /api/dashboard/team-performance
```
Returns average resolution times and metrics per team

---

## 🎯 Sample Data Included

### Employees (9 Total)
| Name | Team | Role |
|------|------|------|
| John Dev | Backend | Developer |
| Charlie Backend | Backend | Developer |
| Frank Backend | Backend | Developer |
| Bob Frontend | Frontend | Developer |
| Diana Frontend | Frontend | Developer |
| Jane DevOps | DevOps | Engineer |
| Eve DevOps | DevOps | Engineer |
| Alice QA | QA | Engineer |
| Grace QA | QA | Engineer |

### Tickets (10 Total)
- Various priorities: Critical, High, Medium, Low
- Multiple statuses: Open, In Progress, Resolved
- Realistic resolution times (hours to days)
- JIRA and ServiceNow ticket formats

---

## 🔍 Troubleshooting

### Issue: "Failed to connect to database"
```powershell
# Verify database file exists
Get-Item it_ops_insights.db

# Reinitialize database
python scripts/init_db.py
```

### Issue: "API endpoints returning 404"
```powershell
# Verify backend is running on port 8000
# Check console for import errors
# Restart backend server
```

### Issue: "Dashboard loads but no data shows"
```powershell
# Check browser console (F12) for network errors
# Verify API is accessible: http://localhost:8000/api/dashboard/teams
# Check that init_db.py was run successfully
```

### Issue: "Port 8000/8080 already in use"
```powershell
# Find process using port
Get-NetTCPConnection -LocalPort 8000

# Kill process
Stop-Process -Id <PID> -Force

# Or use different port
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

### Issue: "Virtual environment not activated"
```powershell
# Make sure you're in the project directory
cd c:\Users\2388132\Downloads\IT-p\it-ops-insights

# Activate venv
.\venv\Scripts\Activate.ps1

# Should see (venv) in prompt
```

---

## ⚙️ Advanced Configuration

### Environment Variables (`.env`)

```
# Database Connection
DATABASE_URL=sqlite:///./it_ops_insights.db

# API Configuration
API_HOST=127.0.0.1
API_PORT=8000

# Frontend Configuration
FRONTEND_HOST=127.0.0.1
FRONTEND_PORT=8080
```

### Changing Database Connection

Edit `.env`:
```
# SQL Server
DATABASE_URL=mssql+pyodbc://SA:Password@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server

# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/it_ops_performance

# MySQL
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/it_ops_performance
```

Then reinitialize:
```powershell
python scripts/init_db.py
```

---

## 📊 Power BI Integration (Optional)

Connect Power BI to your database for advanced analytics:

See detailed guide: [`POWERBI_SETUP.md`](./POWERBI_SETUP.md)

**Quick Steps:**
1. Open Power BI Desktop
2. Get Data → SQL Server
3. Enter server and database details
4. Select tables: DimEmployee, DimTicket
5. Create visualizations from sample DAX measures

---

## 🏗️ Project Structure

```
it-ops-insights/
├── app/
│   ├── main.py              # FastAPI application
│   ├── db.py                # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── routers/
│   │   ├── dashboard.py     # Real-time data endpoints ⭐ NEW
│   │   ├── kpis.py
│   │   ├── tickets.py
│   │   ├── workload.py
│   │   ├── correlations.py
│   │   └── insights.py
│   └── schemas.py
├── web/
│   ├── index.html           # Dashboard UI
│   ├── app.js               # Frontend logic (updated with API calls)
│   └── styles.css           # Styling
├── scripts/
│   ├── init_db.py           # Database initialization ⭐ NEW
│   └── test_connections.py  # Connection tester ⭐ NEW
├── .env                     # Configuration
├── requirements.txt         # Python dependencies
├── it_ops_insights.db       # SQLite database (auto-created)
└── README files/
    ├── GETTING_STARTED.md   # This file
    ├── DATABASE_SETUP.md    # Comprehensive database guide
    ├── SQLSERVER_SETUP.md   # SQL Server quick start
    ├── POWERBI_SETUP.md     # Power BI integration
    └── DATABASE_QUICK_START.md
```

---

## 📝 Key Changes in Phase 9 (Real-Time Database Integration)

### Backend Updates
- ✅ New `app/routers/dashboard.py` with 5 API endpoints
- ✅ Real-time data queries from database
- ✅ Fallback to empty responses if data not found

### Frontend Updates
- ✅ `app.js` updated with `fetchRealData()` async function
- ✅ All dashboard functions now use real API data
- ✅ Fallback to dummy data if API fails (non-breaking)
- ✅ 10 functions updated: loadDashboard, loadTickets, loadTeamMembers, etc.

### Database Updates
- ✅ New `scripts/init_db.py` for sample data
- ✅ Support for SQLite, SQL Server, PostgreSQL, MySQL
- ✅ Updated `.env` with database URL options
- ✅ Updated `requirements.txt` with database drivers

---

## 🎓 Next Steps

1. **Immediate:** Run `python scripts/init_db.py` ← Start here!
2. **Then:** Start both servers and open http://localhost:8080
3. **Verify:** Check that real data displays (not just sample data)
4. **Optional:** Follow [`SQLSERVER_SETUP.md`](./SQLSERVER_SETUP.md) for production database
5. **Advanced:** Follow [`POWERBI_SETUP.md`](./POWERBI_SETUP.md) for analytics

---

## 📞 Support

- **Data Issues:** Check `python scripts/test_connections.py`
- **API Issues:** Check browser console (F12) Network tab
- **Database Issues:** See [`DATABASE_SETUP.md`](./DATABASE_SETUP.md)
- **Power BI Issues:** See [`POWERBI_SETUP.md`](./POWERBI_SETUP.md)

---

## 📄 License

Internal Use - IT Operations Team

**Last Updated:** Phase 9 - Real-Time Database Integration
**Version:** 2.0 - Production Ready
