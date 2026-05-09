# 🔄 Real-Time Database Integration Guide

## Overview
This guide explains how the IT Ops Dashboard connects to real-time databases and persists data including creating and managing tickets.

---

## 📊 Database Architecture

### Current Setup
```
┌─────────────────────────────────────────────────────────┐
│  Frontend (web/index.html + web/app.js)                │
│  - Real-time data fetching via API calls               │
│  - User interactions (create ticket, view teams, etc)  │
└──────────────────────────┬──────────────────────────────┘
                           │ HTTP Requests (JSON)
                           ▼
┌─────────────────────────────────────────────────────────┐
│  FastAPI Backend (app/main.py)                         │
│  - RESTful API Endpoints                               │
│  - Request handling & validation                       │
│  - Business logic                                      │
└──────────────────────────┬──────────────────────────────┘
                           │ SQLAlchemy ORM
                           ▼
┌─────────────────────────────────────────────────────────┐
│  Database Layer (app/db.py)                            │
│  - Connection pooling                                  │
│  - Session management                                 │
│  - Transaction handling                               │
└──────────────────────────┬──────────────────────────────┘
                           │ Database Drivers
                           ▼
┌─────────────────────────────────────────────────────────┐
│  Database Engines                                       │
│  ✓ SQLite (Default) - file based                       │
│  ✓ SQL Server - enterprise                            │
│  ✓ PostgreSQL - open source                           │
│  ✓ MySQL - open source                                │
└─────────────────────────────────────────────────────────┘
```

---

## 🗄️ Database Schema

### Tables

#### 1. **dim_employee** (Employee Master)
```sql
CREATE TABLE dim_employee (
    employee_id STRING PRIMARY KEY,
    name STRING,
    email STRING UNIQUE,
    manager_id STRING,
    team STRING,
    role STRING,
    location STRING,
    is_active BOOLEAN DEFAULT TRUE
);
```

#### 2. **employee** (Employee - Operational)
```sql
CREATE TABLE employee (
    employee_id STRING PRIMARY KEY,
    name STRING,
    email STRING UNIQUE,
    team STRING,
    role STRING  -- Optional
);
```

#### 3. **dim_ticket** (Ticket Master - Main Table)
```sql
CREATE TABLE dim_ticket (
    ticket_id STRING PRIMARY KEY,          -- JIRA-0001, JIRA-0002, etc
    source_system STRING,                  -- WebUI, JIRA, ServiceNow
    project STRING,                        -- Backend, Frontend, DevOps, QA
    issue_type STRING,                     -- Bug, Feature, Performance
    priority STRING,                       -- Low, Medium, High, Critical
    category STRING,                       -- General, Bug, Feature, etc
    created_at DATETIME,                   -- When ticket was created
    resolved_at DATETIME NULL              -- When ticket was resolved (NULL = Open)
);
```

#### 4. **ticket** (Ticket - Operational)
```sql
CREATE TABLE ticket (
    ticket_id STRING PRIMARY KEY,
    category STRING,
    assignee_id STRING,
    resolved_at DATETIME NULL
);
```

#### 5. **fact_tickets_daily** (Daily Aggregates)
```sql
CREATE TABLE fact_tickets_daily (
    date DATE PRIMARY KEY,
    total_tickets INT,
    resolved_tickets INT,
    open_tickets INT,
    avg_resolution_hours FLOAT
);
```

---

## 🔌 Connection Configuration

### Environment Variables (.env)
```dotenv
# Default: SQLite (local file)
DATABASE_URL=sqlite:///./it_ops_insights.db

# Alternative: SQL Server
# DATABASE_URL=mssql+pyodbc://SA:Password@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server

# Alternative: PostgreSQL
# DATABASE_URL=postgresql://user:password@localhost:5432/it_ops_performance

# Alternative: MySQL
# DATABASE_URL=mysql+pymysql://root:password@localhost:3306/it_ops_performance
```

### Code Configuration (app/db.py)
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import settings

# Read DATABASE_URL from environment variables
engine = create_engine(
    settings.database_url,
    echo=False,        # Set to True for SQL query debugging
    future=True        # Use SQLAlchemy 2.0 style
)

# Session factory for database operations
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,   # Manual flush for batch operations
    autocommit=False,  # Explicit transaction control
    future=True
)

# ORM base class for all models
Base = declarative_base()

# Dependency injection for FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # Close connection after request
```

---

## 📡 Real-Time API Endpoints

### 1️⃣ **GET /api/dashboard/teams**
Fetch all teams with performance metrics

**URL:** `http://localhost:8000/api/dashboard/teams`

**Response:**
```json
{
  "teams": [
    {
      "name": "Backend",
      "members": 4,
      "tickets": 8,
      "resolved": 6,
      "avgTime": 2.5,
      "successRate": 75.0,
      "members_list": ["John Dev", "Charlie Backend"]
    }
  ]
}
```

**Database Query:**
```python
teams = db.query(Employee.team).distinct()  # Get unique teams
team_tickets = db.query(DimTicket).filter(DimTicket.project == team_name)
```

---

### 2️⃣ **GET /api/dashboard/tickets**
Fetch all tickets with current status

**URL:** `http://localhost:8000/api/dashboard/tickets`

**Response:**
```json
{
  "tickets": [
    {
      "id": "JIRA-0001",
      "title": "Bug - Database Connection",
      "priority": "High",
      "status": "Open",
      "team": "Backend",
      "created": "2024-01-15"
    }
  ]
}
```

**Database Query:**
```python
tickets = db.query(DimTicket).all()
status = "Resolved" if ticket.resolved_at else "Open"
```

---

### 3️⃣ **POST /api/dashboard/tickets** ⭐ **CREATE TICKET**
Create a new ticket in the database

**URL:** `http://localhost:8000/api/dashboard/tickets`

**Method:** `POST`

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "Fix login page bug",
  "priority": "High",
  "team": "Backend",
  "category": "Bug"
}
```

**Response (Success):**
```json
{
  "success": true,
  "ticket": {
    "id": "JIRA-0011",
    "title": "Fix login page bug",
    "priority": "High",
    "status": "Open",
    "team": "Backend",
    "created": "2024-01-20 14:30:45",
    "message": "✓ Ticket JIRA-0011 created successfully!"
  }
}
```

**Response (Error):**
```json
{
  "success": false,
  "error": "Database connection failed",
  "message": "Failed to create ticket"
}
```

**Database Operation:**
```python
new_ticket = DimTicket(
    ticket_id=f"JIRA-{ticket_count+1}",
    source_system="WebUI",
    project=team,
    priority=priority,
    category=category,
    created_at=datetime.utcnow(),
    resolved_at=None  # New tickets are open
)
db.add(new_ticket)
db.commit()
```

---

### 4️⃣ **PUT /api/dashboard/tickets/{ticket_id}** ⭐ **UPDATE TICKET**
Update ticket status (resolve, reopen)

**URL:** `http://localhost:8000/api/dashboard/tickets/JIRA-0001?status=resolved`

**Method:** `PUT`

**Query Parameter:**
- `status`: "resolved" or "open"

**Response:**
```json
{
  "success": true,
  "message": "Ticket JIRA-0001 status updated to resolved",
  "ticket_id": "JIRA-0001"
}
```

---

### 5️⃣ **GET /api/dashboard/kpis**
Fetch key performance indicators

**URL:** `http://localhost:8000/api/dashboard/kpis`

**Response:**
```json
{
  "total_tickets": 15,
  "resolved_tickets": 10,
  "open_tickets": 5,
  "sla_rate": 85.0,
  "avg_resolution_hours": 48.5,
  "team_efficiency": 78.5
}
```

---

### 6️⃣ **GET /api/dashboard/team-members/{team_name}**
Fetch team members with their metrics

**URL:** `http://localhost:8000/api/dashboard/team-members/Backend`

**Response:**
```json
{
  "team": "Backend",
  "members": [
    {
      "name": "John Dev",
      "email": "john@company.com",
      "role": "Senior Developer",
      "team": "Backend",
      "totalTickets": 12,
      "resolvedTickets": 10,
      "inProgressTickets": 2,
      "avgResolutionTime": "24.5h"
    }
  ]
}
```

---

## 🎯 Frontend Integration

### How Real-Time Data Flows

#### Step 1: Initialize Data on Page Load
```javascript
// Automatically fetch real data when dashboard loads
async function fetchRealData() {
    REAL_DATA.teams = await (await fetch(`${API_BASE}/api/dashboard/teams`)).json();
    REAL_DATA.tickets = await (await fetch(`${API_BASE}/api/dashboard/tickets`)).json();
    REAL_DATA.kpis = await (await fetch(`${API_BASE}/api/dashboard/kpis`)).json();
}
```

#### Step 2: Display Real Data
```javascript
function loadDashboard() {
    // Display real KPIs from database
    const kpis = REAL_DATA.kpis;
    updateKPICard('total-tickets', kpis.total_tickets);
    updateKPICard('resolved-tickets', kpis.resolved_tickets);
    updateKPICard('open-tickets', kpis.open_tickets);
}

function loadTickets() {
    // Display real tickets from database
    const tickets = REAL_DATA.tickets.tickets || [];
    tickets.forEach(ticket => {
        addTicketRow(ticket);
    });
}
```

#### Step 3: Create Ticket (Real-Time Database Insert)
```javascript
async function submitTicket(title, priority, team, category) {
    // Send POST request to create ticket in database
    const response = await fetch(`${API_BASE}/api/dashboard/tickets`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            title: title,
            priority: priority,
            team: team,
            category: category
        })
    });
    
    const result = await response.json();
    if (result.success) {
        // Refresh ticket list from database
        loadTickets();
        alert(`✓ ${result.ticket.message}`);
    }
}
```

---

## 🚀 Testing Real-Time Database Connection

### Test 1: Run Connection Tests
```powershell
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python scripts/test_connections.py
```

Expected Output:
```
🔵 Testing SQLite Connection...
✓ SQLite connection successful!

🎯 Testing Application Database...
✓ Application database connected!
  📊 Employees: 5
  🎫 Tickets: 5

🌐 Testing API Endpoints...
✓ /api/dashboard/teams → 200 OK
✓ /api/dashboard/tickets → 200 OK
✓ /api/dashboard/kpis → 200 OK
```

### Test 2: Create a Ticket via API
```powershell
# Using curl (Windows)
$body = @{
    title = "Test Ticket"
    priority = "High"
    team = "Backend"
    category = "Bug"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://localhost:8000/api/dashboard/tickets" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body

$response.Content | ConvertFrom-Json
```

### Test 3: View Real-Time Data in Dashboard
1. Open http://localhost:8080 in browser
2. Click "Create Ticket" button
3. Fill in details and submit
4. Check that new ticket appears immediately in the dashboard
5. Verify KPI metrics updated automatically

---

## 🔧 Switching Database Backends

### Option 1: Keep SQLite (Default)
```bash
# No changes needed - works out of the box
```

### Option 2: Switch to SQL Server
1. Install ODBC Driver 17: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
2. Update .env:
   ```
   DATABASE_URL=mssql+pyodbc://SA:YourPassword@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
   ```
3. Restart backend

### Option 3: Switch to PostgreSQL
1. Install PostgreSQL: https://www.postgresql.org/download/windows/
2. Create database: `createdb it_ops_performance`
3. Update .env:
   ```
   DATABASE_URL=postgresql://postgres:password@localhost:5432/it_ops_performance
   ```
4. Restart backend

### Option 4: Switch to MySQL
1. Install MySQL: https://dev.mysql.com/downloads/mysql/
2. Create database: `mysql -u root -p` then `CREATE DATABASE it_ops_performance;`
3. Update .env:
   ```
   DATABASE_URL=mysql+pymysql://root:password@localhost:3306/it_ops_performance
   ```
4. Restart backend

---

## 📝 Data Persistence Flow

### Creating a Ticket (End-to-End)

```
1. User clicks "Create Ticket" button
   ↓
2. Modal form opens with fields:
   - Title
   - Priority (Low/Medium/High/Critical)
   - Team (Backend/Frontend/DevOps/QA)
   - Category (Bug/Feature/Performance/Documentation)
   ↓
3. User submits form
   ↓
4. JavaScript calls: POST /api/dashboard/tickets
   ↓
5. FastAPI receives request
   ↓
6. Generate unique ticket_id: JIRA-XXXX
   ↓
7. Create DimTicket object with:
   - ticket_id (unique)
   - source_system: "WebUI"
   - project: team name
   - issue_type: "Bug"
   - priority: user input
   - category: user input
   - created_at: current timestamp
   - resolved_at: NULL (new tickets are open)
   ↓
8. Database INSERT: INSERT INTO dim_ticket VALUES (...)
   ↓
9. Database COMMIT transaction
   ↓
10. Return success response to frontend
   ↓
11. Frontend receives response
   ↓
12. Add ticket to REAL_DATA.tickets array
   ↓
13. Refresh ticket list display
   ↓
14. Refresh KPI metrics (new ticket count increased)
   ↓
15. Show success message to user
```

---

## 🐛 Troubleshooting

### Issue: Database connection fails
**Solution:**
- Check DATABASE_URL in .env
- Verify database server is running
- Check firewall/network connectivity
- Restart backend: `python -m uvicorn app.main:app --reload`

### Issue: Tickets not appearing after creation
**Solution:**
- Check browser console for JavaScript errors (F12)
- Check FastAPI logs for API errors
- Verify database INSERT succeeded: `python scripts/test_connections.py`
- Refresh page: Press F5

### Issue: API returns 500 error
**Solution:**
- Check FastAPI terminal for error messages
- Verify DimTicket model schema matches database
- Check database permissions
- Try running: `python scripts/init_db.py` to recreate tables

### Issue: CORS errors
**Solution:**
Already configured in app/main.py. If errors persist:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📊 Performance Monitoring

Run performance tests:
```powershell
python scripts/performance_monitor.py
```

This will show:
- Database query response times
- API endpoint latency
- System resource usage
- Performance recommendations

---

## 🔒 Security Considerations

1. **SQL Injection Prevention:**
   - SQLAlchemy ORM automatically sanitizes inputs
   - Never use raw SQL strings with user input

2. **Authentication:**
   - Current implementation: no auth (development only)
   - For production: add JWT/API keys

3. **Data Validation:**
   - Use Pydantic models (CreateTicketRequest)
   - Validate all inputs before database operations

4. **Error Handling:**
   - Never expose database connection strings in errors
   - Log errors securely server-side
   - Return generic error messages to frontend

---

## 📚 Additional Resources

- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **SQLAlchemy ORM:** https://docs.sqlalchemy.org/
- **SQLite Guide:** https://www.sqlite.org/
- **SQL Server Setup:** https://learn.microsoft.com/en-us/sql/
- **PostgreSQL Documentation:** https://www.postgresql.org/docs/
- **MySQL Documentation:** https://dev.mysql.com/doc/
