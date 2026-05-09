# 🎯 Quick Reference: Real-Time Database & Ticket Creation

## 🚀 Start the Application

```powershell
# Terminal 1: Start Backend (FastAPI)
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights
$env:PYTHONIOENCODING='utf-8'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Start Frontend (Web Server)
cd C:\Users\2388132\Downloads\IT-p\it-ops-insights\web
python -m http.server 8080
```

Then open: **http://localhost:8080**

---

## 📡 Database Connection

### How It Works
```
User Action in Dashboard
    ↓
Frontend JavaScript (web/app.js)
    ↓
HTTP Request to FastAPI (http://localhost:8000/api/...)
    ↓
FastAPI Processes Request (app/routers/dashboard.py)
    ↓
SQLAlchemy ORM Query/Insert (app/models.py)
    ↓
Database (SQLite: it_ops_insights.db)
    ↓
Response Returns to Frontend
    ↓
Dashboard Updates in Real-Time
```

### Current Database
- **Type:** SQLite
- **Location:** `it_ops_insights.db` (in project root)
- **Tables:** dim_ticket, employee, dim_employee, ticket, fact_tickets_daily

---

## 🎫 Create/Raise Ticket Feature

### In Dashboard UI
1. Click **"Create Ticket"** button (top toolbar)
2. Fill in the modal form:
   - **Ticket Title** (required)
   - **Priority** (Low/Medium/High/Critical)
   - **Team** (Backend/Frontend/DevOps/QA/Unassigned)
   - **Category** (Bug/Feature/Performance/Documentation)
3. Click **"Create Ticket"** button
4. Success message appears
5. New ticket appears immediately in the ticket list
6. KPI metrics update automatically

### Via API (cURL/Postman)
```bash
curl -X POST http://localhost:8000/api/dashboard/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Fix login page bug",
    "priority": "High",
    "team": "Backend",
    "category": "Bug"
  }'
```

### Response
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

---

## 📊 API Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/dashboard/teams` | Fetch all teams with metrics |
| GET | `/api/dashboard/tickets` | Fetch all tickets |
| **POST** | **`/api/dashboard/tickets`** | **🆕 Create new ticket** |
| **PUT** | **`/api/dashboard/tickets/{id}`** | **🆕 Update ticket status** |
| GET | `/api/dashboard/kpis` | Fetch KPIs (real-time) |
| GET | `/api/dashboard/team-members/{team}` | Fetch team member details |
| GET | `/api/dashboard/team-performance` | Fetch team performance metrics |

---

## 🔄 Real-Time Data Flow

### Fetching Data (Automatic on Page Load)
```javascript
// Runs automatically when dashboard loads
async function fetchRealData() {
    // Fetches from database via API
    REAL_DATA.teams = await fetch('/api/dashboard/teams').then(r => r.json());
    REAL_DATA.tickets = await fetch('/api/dashboard/tickets').then(r => r.json());
    REAL_DATA.kpis = await fetch('/api/dashboard/kpis').then(r => r.json());
}
```

### Displaying Real Data
```javascript
function loadDashboard() {
    // Display KPIs from real database
    const kpis = REAL_DATA.kpis;
    updateKPICard('total-tickets', kpis.total_tickets);
    updateKPICard('resolved-tickets', kpis.resolved_tickets);
}

function loadTickets() {
    // Display tickets from real database
    const tickets = REAL_DATA.tickets.tickets || [];
    // Render each ticket in the table
}
```

### Creating Ticket (Real Database Insert)
```javascript
async function submitTicket(title, priority, team, category) {
    // POST to API which inserts into database
    const response = await fetch('/api/dashboard/tickets', {
        method: 'POST',
        body: JSON.stringify({
            title, priority, team, category
        })
    });
    
    // Refresh display
    loadTickets();
    loadDashboard();
}
```

---

## 🗄️ Database Tables

### dim_ticket (Main Tickets Table)
```sql
CREATE TABLE dim_ticket (
    ticket_id VARCHAR PRIMARY KEY,      -- JIRA-0001, JIRA-0002, etc.
    source_system VARCHAR,              -- WebUI, JIRA, ServiceNow
    project VARCHAR,                    -- Backend, Frontend, DevOps, QA
    issue_type VARCHAR,                 -- Bug, Feature, Performance
    priority VARCHAR,                   -- Low, Medium, High, Critical
    category VARCHAR,                   -- Bug, Feature, Performance, Documentation
    created_at DATETIME,                -- Ticket creation timestamp
    resolved_at DATETIME NULL           -- Resolution timestamp (NULL = Open)
);
```

**Sample Data:**
```sql
INSERT INTO dim_ticket VALUES (
    'JIRA-0001',
    'WebUI',
    'Backend',
    'Bug',
    'High',
    'Bug',
    '2024-01-20 14:30:45',
    NULL  -- NULL means ticket is still Open
);
```

### employee (Team Members)
```sql
CREATE TABLE employee (
    employee_id VARCHAR PRIMARY KEY,
    name VARCHAR,
    email VARCHAR UNIQUE,
    team VARCHAR,
    role VARCHAR
);
```

---

## ✅ Testing

### Test 1: Verify Database Connection
```powershell
python scripts/test_connections.py
```

Expected: Shows ✅ SQLite connection successful

### Test 2: Create Ticket via API
```powershell
$body = @{
    title = "Test Bug"
    priority = "High"
    team = "Backend"
    category = "Bug"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/api/dashboard/tickets" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

### Test 3: Check in Dashboard
1. Open http://localhost:8080
2. Create a ticket via UI
3. Verify it appears immediately
4. Check KPI count increased

---

## 🔍 Monitoring Queries

### View All Tickets
```sql
SELECT * FROM dim_ticket ORDER BY created_at DESC;
```

### Count Open vs Resolved
```sql
SELECT 
    COUNT(*) as total,
    SUM(CASE WHEN resolved_at IS NULL THEN 1 ELSE 0 END) as open,
    SUM(CASE WHEN resolved_at IS NOT NULL THEN 1 ELSE 0 END) as resolved
FROM dim_ticket;
```

### Tickets by Team
```sql
SELECT project as team, COUNT(*) as count FROM dim_ticket GROUP BY project;
```

### Tickets by Priority
```sql
SELECT priority, COUNT(*) as count FROM dim_ticket GROUP BY priority;
```

---

## 🔐 Key Features

✅ **Real-Time Data** - Database reflects changes instantly
✅ **Persistent Storage** - Data survives app restart
✅ **Transaction Safety** - All-or-nothing database operations
✅ **Error Handling** - Graceful failure with user feedback
✅ **Multi-Database Support** - Switch to SQL Server/PostgreSQL/MySQL anytime
✅ **API Validation** - Pydantic models validate all inputs
✅ **CORS Enabled** - Frontend can call backend from different port

---

## 🚨 Common Issues

| Problem | Solution |
|---------|----------|
| Tickets not saving | Restart backend, check error logs |
| Database locked error | Close all connections, restart backend |
| "Failed to create ticket" | Check if `team` field is valid |
| API returns 500 error | Check FastAPI terminal for error message |
| CORS error | Ensure backend is running on port 8000 |

---

## 📚 Full Documentation

See `REALTIME_DATABASE_GUIDE.md` for:
- Complete database schema
- All API endpoints with examples
- Switching database backends
- Security considerations
- Performance optimization
- Troubleshooting guide

---

## 🎯 Next Steps

1. ✅ **Phase 3 (Complete):** Ticket creation feature implemented
2. 🟡 **Phase 4 (Testing):** Write unit tests for API endpoints
3. ⏳ **Phase 5 (Demo):** Demonstrate to stakeholders
4. ⏳ **Production:** Deploy to SQL Server with authentication
