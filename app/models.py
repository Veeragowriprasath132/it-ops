from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean
from .db import Base


class DimEmployee(Base):
    __tablename__ = "dim_employee"

    employee_id = Column(String, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    manager_id = Column(String)
    team = Column(String)
    role = Column(String)
    location = Column(String)
    is_active = Column(Boolean, default=True)


class Employee(Base):
    __tablename__ = "employee"

    employee_id = Column(String, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    team = Column(String, index=True)


class Ticket(Base):
    __tablename__ = "ticket"

    ticket_id = Column(String, primary_key=True, index=True)
    category = Column(String, index=True)
    assignee_id = Column(String, index=True)
    resolved_at = Column(DateTime, index=True)


class DimTicket(Base):
    __tablename__ = "dim_ticket"

    ticket_id = Column(String, primary_key=True, index=True)
    source_system = Column(String, index=True)
    project = Column(String)
    issue_type = Column(String)
    priority = Column(String)
    category = Column(String)
    created_at = Column(DateTime)
    resolved_at = Column(DateTime)


class FactTicketsDaily(Base):
    __tablename__ = "fact_tickets_daily"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, index=True)
    ticket_id = Column(String, index=True)
    status = Column(String)
    sla_met = Column(Boolean)
    first_response_minutes = Column(Float)
    resolution_minutes = Column(Float)
    reopen_count = Column(Integer)


class FactWorkloadDaily(Base):
    __tablename__ = "fact_workload_daily"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, index=True)
    employee_id = Column(String, index=True)
    meetings_minutes = Column(Float)
    emails_sent = Column(Integer)
    focus_minutes = Column(Float)
    github_commits = Column(Integer)
    github_prs = Column(Integer)
    jira_updates = Column(Integer)


class FactBacklogDaily(Base):
    __tablename__ = "fact_backlog_daily"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, index=True)
    team = Column(String, index=True)
    open_tickets_count = Column(Integer)
