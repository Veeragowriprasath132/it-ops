#!/usr/bin/env python
"""
Database Initialization Script
Initialize the database with sample data for IT Ops Dashboard
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db import engine, SessionLocal, Base
from app.models import DimEmployee, DimTicket, FactTicketsDaily
from sqlalchemy import text

def init_database():
    """Initialize database with schema and sample data"""
    print("🔧 Initializing database...")
    
    try:
        # Create all tables
        print("📋 Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("✓ Tables created successfully")
        
        # Get database session
        db = SessionLocal()
        
        # Check if data already exists
        existing_employees = db.query(DimEmployee).count()
        if existing_employees > 0:
            print("⚠️  Database already contains data. Skipping sample data insertion.")
            db.close()
            return
        
        # Sample Employees
        print("👥 Inserting sample employees...")
        employees = [
            DimEmployee(
                employee_id="E001",
                name="John Dev",
                email="john.dev@company.com",
                manager_id=None,
                team="Backend",
                role="Senior Backend Developer",
                location="New York"
            ),
            DimEmployee(
                employee_id="E002",
                name="Charlie Backend",
                email="charlie.backend@company.com",
                manager_id="E001",
                team="Backend",
                role="Backend Developer",
                location="New York"
            ),
            DimEmployee(
                employee_id="E003",
                name="Frank Backend",
                email="frank.backend@company.com",
                manager_id="E001",
                team="Backend",
                role="Backend Developer",
                location="San Francisco"
            ),
            DimEmployee(
                employee_id="E004",
                name="Bob Frontend",
                email="bob.frontend@company.com",
                manager_id=None,
                team="Frontend",
                role="Senior Frontend Developer",
                location="San Francisco"
            ),
            DimEmployee(
                employee_id="E005",
                name="Diana Frontend",
                email="diana.frontend@company.com",
                manager_id="E004",
                team="Frontend",
                role="Frontend Developer",
                location="Austin"
            ),
            DimEmployee(
                employee_id="E006",
                name="Jane DevOps",
                email="jane.devops@company.com",
                manager_id=None,
                team="DevOps",
                role="DevOps Engineer",
                location="Seattle"
            ),
            DimEmployee(
                employee_id="E007",
                name="Eve DevOps",
                email="eve.devops@company.com",
                manager_id="E006",
                team="DevOps",
                role="DevOps Engineer",
                location="Seattle"
            ),
            DimEmployee(
                employee_id="E008",
                name="Alice QA",
                email="alice.qa@company.com",
                manager_id=None,
                team="QA",
                role="QA Lead",
                location="Austin"
            ),
            DimEmployee(
                employee_id="E009",
                name="Grace QA",
                email="grace.qa@company.com",
                manager_id="E008",
                team="QA",
                role="QA Engineer",
                location="Austin"
            ),
        ]
        
        for emp in employees:
            db.add(emp)
        
        db.commit()
        print(f"✓ Added {len(employees)} employees")
        
        # Sample Tickets
        print("🎫 Inserting sample tickets...")
        today = datetime.now()
        
        tickets = [
            DimTicket(
                ticket_id="JIRA-001",
                source_system="JIRA",
                project="Backend",
                issue_type="Bug",
                priority="Critical",
                category="Performance",
                created_at=today - timedelta(days=5),
                resolved_at=None
            ),
            DimTicket(
                ticket_id="JIRA-002",
                source_system="JIRA",
                project="Backend",
                issue_type="Feature",
                priority="High",
                category="Database",
                created_at=today - timedelta(days=10),
                resolved_at=today - timedelta(days=8)
            ),
            DimTicket(
                ticket_id="JIRA-003",
                source_system="JIRA",
                project="Frontend",
                issue_type="Bug",
                priority="Medium",
                category="UI",
                created_at=today - timedelta(days=7),
                resolved_at=today - timedelta(days=6)
            ),
            DimTicket(
                ticket_id="JIRA-004",
                source_system="JIRA",
                project="Backend",
                issue_type="Feature",
                priority="Medium",
                category="API",
                created_at=today - timedelta(days=3),
                resolved_at=None
            ),
            DimTicket(
                ticket_id="JIRA-005",
                source_system="JIRA",
                project="Frontend",
                issue_type="Bug",
                priority="High",
                category="Performance",
                created_at=today - timedelta(days=4),
                resolved_at=None
            ),
            DimTicket(
                ticket_id="SNOW-001",
                source_system="ServiceNow",
                project="DevOps",
                issue_type="Incident",
                priority="Critical",
                category="Infrastructure",
                created_at=today - timedelta(days=2),
                resolved_at=None
            ),
            DimTicket(
                ticket_id="SNOW-002",
                source_system="ServiceNow",
                project="DevOps",
                issue_type="Change",
                priority="Medium",
                category="Configuration",
                created_at=today - timedelta(days=6),
                resolved_at=today - timedelta(days=4)
            ),
            DimTicket(
                ticket_id="SNOW-003",
                source_system="ServiceNow",
                project="QA",
                issue_type="Incident",
                priority="High",
                category="Testing",
                created_at=today - timedelta(days=1),
                resolved_at=None
            ),
            DimTicket(
                ticket_id="JIRA-006",
                source_system="JIRA",
                project="Backend",
                issue_type="Bug",
                priority="Low",
                category="Documentation",
                created_at=today - timedelta(days=8),
                resolved_at=today - timedelta(days=5)
            ),
            DimTicket(
                ticket_id="JIRA-007",
                source_system="JIRA",
                project="QA",
                issue_type="Feature",
                priority="Medium",
                category="Testing",
                created_at=today - timedelta(days=9),
                resolved_at=today - timedelta(days=3)
            ),
        ]
        
        for ticket in tickets:
            db.add(ticket)
        
        db.commit()
        print(f"✓ Added {len(tickets)} tickets")
        
        # Summary
        print("\n" + "="*50)
        print("✓ Database initialized successfully!")
        print("="*50)
        print(f"Employees: {db.query(DimEmployee).count()}")
        print(f"Tickets: {db.query(DimTicket).count()}")
        print("\nYou can now:")
        print("1. Access the dashboard at http://localhost:8080")
        print("2. Query data using the API endpoints")
        print("3. Connect to the database with SSMS or Power BI")
        print("="*50)
        
        db.close()
        
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    init_database()
