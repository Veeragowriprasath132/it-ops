"""Ingestion entry point. Uses mock data when MOCK_MODE is true."""
import os
import argparse
from datetime import datetime, date, timedelta
from ..db import engine, SessionLocal
from ..models import Base, FactBacklogDaily, Ticket, Employee
from sqlalchemy import func
from . import jira, servicenow, ms_graph, github
from .transform import load_tickets, load_workload


def update_backlog_daily(db):
    """Count open tickets per team and upsert into fact_backlog_daily for today."""
    today = date.today()
    db.query(FactBacklogDaily).filter(FactBacklogDaily.date == today).delete()
    q = (
        db.query(
            (Employee.team).label("team"),
            func.count(Ticket.ticket_id).label("open_cnt")
        )
        .outerjoin(Employee, Employee.employee_id == Ticket.assignee_id)
        .filter(Ticket.resolved_at.is_(None))
        .group_by(Employee.team)
    ).all()
    for team, open_cnt in q:
        db.add(FactBacklogDaily(date=today, team=team or "Unknown", open_tickets_count=int(open_cnt or 0)))


def run_ingestion(source: str = "all", days: int = 30):
    """
    Run ingestion for specified sources.
    
    Args:
        source: 'jira', 'snow', or 'all'
        days: lookback period in days
    """
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    since = datetime.now() - timedelta(days=days)
    all_tickets = []
    
    try:
        if os.getenv("MOCK_MODE", "true").lower() == "true":
            print(f"[Ingest] Running MOCK mode, source={source}")
        else:
            print(f"[Ingest] Running REAL mode, source={source}, since={since.date()}")
        
        # Fetch tickets based on source
        if source in ("jira", "all"):
            print("[Ingest] Fetching Jira...")
            jira_tickets = jira.fetch_jira_tickets(since)
            all_tickets.extend(jira_tickets)
            print(f"[Ingest] Jira: {len(jira_tickets)} tickets")
        
        if source in ("snow", "all"):
            print("[Ingest] Fetching ServiceNow...")
            snow_tickets = servicenow.fetch_servicenow_incidents(since)
            all_tickets.extend(snow_tickets)
            print(f"[Ingest] ServiceNow: {len(snow_tickets)} incidents")
        
        # Load tickets
        load_tickets(db, all_tickets)
        print(f"[Ingest] Loaded {len(all_tickets)} tickets total")
        
        # Fetch and load workload for today
        today = datetime.now().date()
        ms_workload = ms_graph.fetch_workload_for_date(today)
        gh_activity = github.fetch_github_activity(today)
        load_workload(db, today, ms_workload, gh_activity)
        
        # Update backlog before committing
        update_backlog_daily(db)
        db.commit()
        print("[Ingest] Ingestion completed successfully.")
        
    except Exception as e:
        print(f"[Ingest] Error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IT Ops Insights Ingestion")
    parser.add_argument("--source", choices=["jira", "snow", "all"], default="all",
                        help="Data source(s) to ingest")
    parser.add_argument("--days", type=int, default=30,
                        help="Lookback period in days (default: 30)")
    args = parser.parse_args()
    
    run_ingestion(source=args.source, days=args.days)

