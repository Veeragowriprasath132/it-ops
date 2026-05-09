# IT Ops Dashboard - Database Setup Guide

## Option 1: SQL Server (Recommended)

### Prerequisites
- SQL Server 2019 or later installed
- SQL Server Management Studio (SSMS) installed
- pyodbc or mssql-python driver

### Installation Steps

#### Step 1: Install SQL Server Driver
```bash
pip install pyodbc
pip install python-dateutil
pip install mssql-python  # Optional, alternative to pyodbc
```

#### Step 2: Create Database in SSMS

```sql
-- Open SSMS and run this script
CREATE DATABASE IT_Ops_Performance;
GO

USE IT_Ops_Performance;
GO

-- Create Employees table
CREATE TABLE dim_employee (
    employee_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    manager_id VARCHAR(50),
    team VARCHAR(100),
    role VARCHAR(100),
    location VARCHAR(100),
    is_active BIT DEFAULT 1,
    created_at DATETIME DEFAULT GETDATE()
);

-- Create Tickets table
CREATE TABLE dim_ticket (
    ticket_id VARCHAR(50) PRIMARY KEY,
    source_system VARCHAR(50),
    project VARCHAR(100),
    issue_type VARCHAR(100),
    priority VARCHAR(20),
    category VARCHAR(100),
    created_at DATETIME,
    resolved_at DATETIME,
    created_date DATETIME DEFAULT GETDATE()
);

-- Create sample data
INSERT INTO dim_employee (employee_id, name, email, team, role, location) 
VALUES 
('E001', 'John Dev', 'john.dev@company.com', 'Backend', 'Senior Backend Developer', 'New York'),
('E002', 'Bob Frontend', 'bob.frontend@company.com', 'Frontend', 'Senior Frontend Developer', 'San Francisco'),
('E003', 'Jane DevOps', 'jane.devops@company.com', 'DevOps', 'DevOps Engineer', 'Seattle'),
('E004', 'Alice QA', 'alice.qa@company.com', 'QA', 'QA Lead', 'Austin');

INSERT INTO dim_ticket (ticket_id, source_system, project, issue_type, priority, category, created_at, resolved_at)
VALUES
('JIRA-001', 'JIRA', 'Backend', 'Bug', 'Critical', 'Performance', '2026-03-24 10:00:00', NULL),
('JIRA-002', 'JIRA', 'Frontend', 'Feature', 'High', 'UI', '2026-03-23 14:30:00', '2026-03-25 09:15:00'),
('SNOW-001', 'ServiceNow', 'DevOps', 'Incident', 'Critical', 'Infrastructure', '2026-03-21 08:00:00', NULL);

GO
```

#### Step 3: Update Environment Variables

Update your `.env` file:
```env
APP_ENV=prod
DATABASE_URL=mssql+pyodbc://SA:YourPassword@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
MOCK_MODE=false
```

Or for Windows Authentication:
```env
DATABASE_URL=mssql+pyodbc://@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes
```

---

## Option 2: PostgreSQL (Alternative)

### Installation Steps

```bash
pip install psycopg2-binary
```

Update `.env`:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/it_ops_performance
```

---

## Option 3: MySQL (Alternative)

### Installation Steps

```bash
pip install mysql-connector-python
```

Update `.env`:
```env
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/it_ops_performance
```

---

## Connecting Power BI

### Step 1: In Power BI Desktop
1. Click **Get Data** → **SQL Server**
2. Enter Server: `localhost` (or your server name)
3. Enter Database: `IT_Ops_Performance`
4. Click OK

### Step 2: Select Tables
- dim_employee
- dim_ticket
- fact_tickets_daily (when available)

### Step 3: Create Visualizations
- Team Performance Charts
- Ticket Resolution Trends
- SLA Compliance Dashboard
- Employee Workload Distribution

---

## Connecting SSMS

1. Open SQL Server Management Studio
2. Server Name: `localhost` or `YOUR_SERVER_NAME`
3. Authentication: Windows Authentication or SQL Authentication
4. Click Connect

Query the data:
```sql
USE IT_Ops_Performance;

-- View all employees
SELECT * FROM dim_employee;

-- View all tickets
SELECT * FROM dim_ticket;

-- Tickets by team
SELECT project, COUNT(*) as total_tickets
FROM dim_ticket
GROUP BY project;

-- Average resolution time
SELECT 
    project,
    AVG(DATEDIFF(HOUR, created_at, resolved_at)) as avg_resolution_hours
FROM dim_ticket
WHERE resolved_at IS NOT NULL
GROUP BY project;
```

---

## API Endpoints (Real Database)

Your application already connects to these endpoints:

- `GET /api/dashboard/teams` - Team statistics
- `GET /api/dashboard/tickets` - All tickets
- `GET /api/dashboard/kpis` - Performance KPIs
- `GET /api/dashboard/team-members/{team}` - Team member details
- `GET /api/dashboard/team-performance` - Team metrics

---

## Testing Connection

Run this Python script to test:

```python
from app.db import engine, get_db
from app.models import Employee, DimTicket

try:
    connection = engine.connect()
    print("✓ Database connection successful!")
    connection.close()
except Exception as e:
    print(f"✗ Connection failed: {e}")
```

---

## Docker Option (Easiest)

Run SQL Server in Docker:

```bash
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=YourPassword123!" -p 1433:1433 -d mcr.microsoft.com/mssql/server:2019-latest
```

Then use in `.env`:
```env
DATABASE_URL=mssql+pyodbc://SA:YourPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server
```

