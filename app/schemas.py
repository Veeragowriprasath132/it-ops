from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DimEmployee(BaseModel):
    employee_id: str
    name: str
    email: str
    manager_id: Optional[str]
    team: str
    role: str
    location: str
    is_active: bool = True

    class Config:
        orm_mode = True


class DimTicket(BaseModel):
    ticket_id: str
    source_system: str
    project: str
    issue_type: str
    priority: str
    category: str
    created_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        orm_mode = True


class FactTicketsDaily(BaseModel):
    id: int
    date: datetime
    ticket_id: str
    status: str
    sla_met: bool
    first_response_minutes: Optional[float]
    resolution_minutes: Optional[float]
    reopen_count: int

    class Config:
        orm_mode = True


class FactWorkloadDaily(BaseModel):
    id: int
    date: datetime
    employee_id: str
    meetings_minutes: float
    emails_sent: int
    focus_minutes: float
    github_commits: int
    github_prs: int
    jira_updates: int

    class Config:
        orm_mode = True


class FactBacklogDaily(BaseModel):
    id: int
    date: datetime
    team: str
    open_tickets_count: int

    class Config:
        orm_mode = True
