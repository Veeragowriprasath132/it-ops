# Power BI Integration Guide

## Connect Power BI to Your Database

### Step 1: Download Power BI Desktop
- Download from: https://powerbi.microsoft.com/downloads/
- Install and launch Power BI Desktop

### Step 2: Get Data from SQL Server

1. Click **Get Data**
2. Select **SQL Server**
3. Enter connection details:
   - **Server**: `localhost` (or your server name)
   - **Database**: Leave blank (or enter database name)
   - Click **OK**

### Step 3: Authentication

- If using Docker/Local SQL Server:
  - Select **Database** tab
  - Username: `SA`
  - Password: `YourPassword123!`
  - Click **Connect**

### Step 4: Select Tables

Select these tables:
- ✓ `dim_employee`
- ✓ `dim_ticket`
- ✓ `fact_tickets_daily` (when available)

Click **Load**

---

## Create Visualizations

### 1. Team Performance Dashboard

**Table Visual**: Employee stats by team
- Fields: team, COUNT(employee_id), AVG(resolution_time)
- Filter: is_active = true

**Bar Chart**: Tickets by team
- X-axis: project (from dim_ticket)
- Y-axis: COUNT(ticket_id)
- Color: priority

### 2. SLA Compliance

**Gauge Chart**: Overall SLA Compliance
- Value: Percentage of resolved tickets
- Target: 95%
- Minimum: 0%
- Maximum: 100%

**Line Chart**: Trend over time
- X-axis: created_at (date)
- Y-axis: COUNT(ticket_id)
- Legend: status

### 3. Ticket Resolution Trends

**Column Chart**: Resolution time distribution
- X-axis: priority
- Y-axis: AVG(DATEDIFF(HOUR, created_at, resolved_at))
- Color: project

### 4. Employee Workload

**Table**: Employee ticket assignments
- Columns: name, email, team, total_tickets, resolved_tickets, avg_resolution_time

---

## Sample Power BI Measures

Create these in Power BI for advanced analytics:

```dax
// Total Tickets
Total Tickets = COUNTROWS('dim_ticket')

// Resolved Tickets
Resolved Tickets = CALCULATE(
    COUNTROWS('dim_ticket'),
    'dim_ticket'[resolved_at] <> BLANK()
)

// Open Tickets
Open Tickets = [Total Tickets] - [Resolved Tickets]

// SLA Compliance %
SLA Compliance = 
DIVIDE(
    [Resolved Tickets],
    [Total Tickets],
    0
) * 100

// Average Resolution Hours
Avg Resolution Hours = 
AVERAGEX(
    FILTER('dim_ticket', 'dim_ticket'[resolved_at] <> BLANK()),
    HOUR('dim_ticket'[resolved_at]) - HOUR('dim_ticket'[created_at])
)

// Critical Tickets Open
Critical Open = 
CALCULATE(
    COUNTROWS('dim_ticket'),
    'dim_ticket'[priority] = "Critical",
    'dim_ticket'[resolved_at] = BLANK()
)
```

---

## Publish to Power BI Service

### Step 1: Save Your Report
- File → Save
- Save to your local workspace

### Step 2: Publish to Cloud
1. Click **Publish** in ribbon
2. Select destination workspace
3. Sign in with Power BI account

### Step 3: Configure Data Refresh
1. Go to Power BI Service
2. Dataset Settings
3. Configure refresh schedule
4. Enable gateway for SQL Server connection

---

## Real-Time Updates

For real-time dashboard updates:

1. Use **Direct Query** instead of Import
2. Set refresh schedule to every 15-30 minutes
3. Or subscribe to reports for automatic emails

---

## Tips for Best Results

✓ **Performance**: Filter by date ranges
✓ **Drill-through**: Link multiple pages
✓ **Mobile**: Optimize for phone/tablet
✓ **Security**: Use Row-Level Security (RLS)
✓ **Collaboration**: Share dashboards with team

---

## Troubleshooting

### "SQL Server connection failed"
- Verify DATABASE_URL in .env
- Check firewall settings
- Ensure SQL Server service is running

### "No data appears"
- Run: `python scripts/init_db.py`
- Check if sample data was inserted
- Verify table queries

### Power BI can't find tables
- In Power BI: Get Data → SQL Server (again)
- Select correct database
- Refresh data connection

---

## Dashboard URL Structure

Once published to Power BI Service:
```
https://powerbi.microsoft.com/groups/me/reports/[ReportID]
```

You can also embed in your web app with Power BI Embedded API.

