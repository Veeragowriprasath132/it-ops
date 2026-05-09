from sqlalchemy.orm import Session
from ..models import DimEmployee, DimTicket, FactTicketsDaily, FactWorkloadDaily, FactBacklogDaily, Ticket, Employee
from datetime import datetime


def upsert_employee(db: Session, email: str, name: str = None, team: str = "Unknown"):
    """Upsert employee dimension."""
    employee = db.query(DimEmployee).filter(DimEmployee.email == email).first()
    if not employee:
        employee = DimEmployee(
            employee_id=email,
            name=name or email.split('@')[0].title(),
            email=email,
            team=team,
            role="Engineer",
            location="Remote",
            is_active=True
        )
        db.add(employee)
    
    # Also add to Employee table
    emp = db.query(Employee).filter(Employee.email == email).first()
    if not emp:
        emp = Employee(
            employee_id=email,
            name=name or email.split('@')[0].title(),
            email=email,
            team=team
        )
        db.add(emp)
    
    return employee


def load_tickets(db: Session, records):
    """Load ticket records into dims and facts."""
    for record in records:
        # Upsert dim_ticket
        ticket = db.query(DimTicket).filter(DimTicket.ticket_id == record["ticket_id"]).first()
        if not ticket:
            ticket = DimTicket(
                ticket_id=record["ticket_id"],
                source_system=record["source_system"],
                project=record["project"],
                issue_type=record["issue_type"],
                priority=record["priority"],
                category=record["category"],
                created_at=record["created_at"],
                resolved_at=record["resolved_at"]
            )
            db.add(ticket)
        
        # Upsert employee
        upsert_employee(db, record["assignee_email"], team=record["project"])
        
        # Add to Ticket table
        ticket_summary = Ticket(
            ticket_id=record["ticket_id"],
            category=record["category"],
            assignee_id=record["assignee_email"],
            resolved_at=record["resolved_at"]
        )
        db.add(ticket_summary)
        
        # Append fact_tickets_daily
        fact = FactTicketsDaily(
            date=datetime.now().date(),
            ticket_id=record["ticket_id"],
            status=record["status"],
            sla_met=record["sla_met"],
            first_response_minutes=record["first_response_minutes"],
            resolution_minutes=record["resolution_minutes"],
            reopen_count=record["reopen_count"]
        )
        db.add(fact)


def load_workload(db: Session, date, workload_records, code_records):
    """Load workload records into fact_workload_daily, merging MS Graph and GitHub."""
    # Merge records by employee_id
    merged = {}
    for w in workload_records:
        merged[w["employee_id"]] = w
    for c in code_records:
        if c["employee_id"] in merged:
            merged[c["employee_id"]].update(c)
        else:
            merged[c["employee_id"]] = c
    
    for emp_id, data in merged.items():
        fact = FactWorkloadDaily(
            date=date,
            employee_id=emp_id,
            meetings_minutes=data.get("meetings_minutes", 0),
            emails_sent=data.get("emails_sent", 0),
            focus_minutes=data.get("focus_minutes", 0),
            github_commits=data.get("github_commits", 0),
            github_prs=data.get("github_prs", 0),
            jira_updates=data.get("jira_updates", 0)
        )
        db.add(fact)
