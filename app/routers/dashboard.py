from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from pydantic import BaseModel
from uuid import uuid4
from ..db import get_db
from ..models import Employee, Ticket, DimTicket

# Pydantic model for creating tickets
class CreateTicketRequest(BaseModel):
    title: str
    priority: str = "Medium"
    team: str = "Unassigned"
    category: str = "General"

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/teams")
def get_teams(db: Session = Depends(get_db)):
    """Get all teams with statistics"""
    try:
        # Get unique teams and their stats
        teams_query = db.query(Employee.team).distinct().all()
        teams_list = []
        
        for team_row in teams_query:
            team_name = team_row[0]
            if not team_name:
                continue
                
            # Get team members
            members = db.query(Employee).filter(Employee.team == team_name).all()
            member_count = len(members)
            
            # Get team tickets
            team_tickets = db.query(DimTicket).filter(
                DimTicket.project == team_name
            ).all()
            
            total_tickets = len(team_tickets)
            resolved_tickets = len([t for t in team_tickets if t.resolved_at])
            
            # Calculate average resolution time
            resolved_times = []
            for ticket in team_tickets:
                if ticket.created_at and ticket.resolved_at:
                    resolution_time = (ticket.resolved_at - ticket.created_at).total_seconds() / 3600
                    resolved_times.append(resolution_time)
            
            avg_time = sum(resolved_times) / len(resolved_times) if resolved_times else 0
            success_rate = (resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0
            
            teams_list.append({
                "name": team_name,
                "members": member_count,
                "tickets": total_tickets,
                "resolved": resolved_tickets,
                "avgTime": round(avg_time, 1),
                "successRate": round(success_rate, 1),
                "members_list": [m.name for m in members]
            })
        
        return {"teams": teams_list}
    except Exception as e:
        return {"error": str(e), "teams": []}

@router.get("/team-members/{team_name}")
def get_team_members(team_name: str, db: Session = Depends(get_db)):
    """Get all members of a team with their work details"""
    try:
        members = db.query(Employee).filter(Employee.team == team_name).all()
        members_list = []
        
        for member in members:
            # Get member's tickets
            member_tickets = db.query(DimTicket).filter(
                DimTicket.project == team_name
            ).all()
            
            total = len(member_tickets)
            resolved = len([t for t in member_tickets if t.resolved_at])
            in_progress = total - resolved
            
            # Calculate avg resolution time
            resolved_times = []
            for ticket in member_tickets:
                if ticket.created_at and ticket.resolved_at:
                    resolution_time = (ticket.resolved_at - ticket.created_at).total_seconds() / 3600
                    resolved_times.append(resolution_time)
            
            avg_time = sum(resolved_times) / len(resolved_times) if resolved_times else 0
            
            members_list.append({
                "name": member.name,
                "email": member.email,
                "role": member.role or "Team Member",
                "team": member.team,
                "totalTickets": total,
                "resolvedTickets": resolved,
                "inProgressTickets": in_progress,
                "avgResolutionTime": f"{round(avg_time, 1)}h"
            })
        
        return {"members": members_list, "team": team_name}
    except Exception as e:
        return {"error": str(e), "members": []}

@router.get("/tickets")
def get_all_tickets(db: Session = Depends(get_db)):
    """Get all tickets with details"""
    try:
        tickets = db.query(DimTicket).all()
        tickets_list = []
        
        for ticket in tickets:
            tickets_list.append({
                "id": ticket.ticket_id,
                "title": f"{ticket.issue_type} - {ticket.category}",
                "priority": ticket.priority or "Medium",
                "status": "Resolved" if ticket.resolved_at else "Open",
                "team": ticket.project or "Unassigned",
                "created": ticket.created_at.strftime("%Y-%m-%d") if ticket.created_at else "N/A"
            })
        
        return {"tickets": tickets_list}
    except Exception as e:
        return {"error": str(e), "tickets": []}

@router.get("/kpis")
def get_kpis(db: Session = Depends(get_db)):
    """Get KPI metrics"""
    try:
        all_tickets = db.query(DimTicket).all()
        total_tickets = len(all_tickets)
        resolved_tickets = len([t for t in all_tickets if t.resolved_at])
        open_tickets = total_tickets - resolved_tickets
        
        # Calculate SLA rate
        sla_rate = (resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0
        
        # Calculate average resolution time
        resolved_times = []
        for ticket in all_tickets:
            if ticket.created_at and ticket.resolved_at:
                resolution_time = (ticket.resolved_at - ticket.created_at).total_seconds() / 3600
                resolved_times.append(resolution_time)
        
        avg_resolution = sum(resolved_times) / len(resolved_times) if resolved_times else 0
        
        return {
            "total_tickets": total_tickets,
            "resolved_tickets": resolved_tickets,
            "open_tickets": open_tickets,
            "sla_rate": round(sla_rate, 1),
            "avg_resolution_hours": round(avg_resolution, 1),
            "team_efficiency": round(min(95, sla_rate + 10), 1)
        }
    except Exception as e:
        return {"error": str(e)}

@router.get("/team-performance")
def get_team_performance(db: Session = Depends(get_db)):
    """Get team performance metrics"""
    try:
        teams_query = db.query(Employee.team).distinct().all()
        performance = []
        
        for team_row in teams_query:
            team_name = team_row[0]
            if not team_name:
                continue
            
            tickets = db.query(DimTicket).filter(DimTicket.project == team_name).all()
            
            # Calculate metrics
            resolved_times = []
            for ticket in tickets:
                if ticket.created_at and ticket.resolved_at:
                    resolution_time = (ticket.resolved_at - ticket.created_at).total_seconds() / 3600
                    resolved_times.append(resolution_time)
            
            avg_time = sum(resolved_times) / len(resolved_times) if resolved_times else 0
            
            performance.append({
                "team": team_name,
                "avgTime": round(avg_time, 1)
            })
        
        return {"performance": performance}
    except Exception as e:
        return {"error": str(e), "performance": []}


@router.post("/tickets")
def create_ticket(ticket_request: CreateTicketRequest, db: Session = Depends(get_db)):
    """Create/Raise a new ticket in the database"""
    try:
        # Generate unique ticket ID
        ticket_id = f"JIRA-{str(len(db.query(DimTicket).all()) + 1).zfill(4)}"
        
        # Create new ticket in DimTicket table
        new_ticket = DimTicket(
            ticket_id=ticket_id,
            source_system="WebUI",
            project=ticket_request.team,
            issue_type="Bug",
            priority=ticket_request.priority,
            category=ticket_request.category,
            created_at=datetime.utcnow(),
            resolved_at=None  # Newly created tickets are not resolved
        )
        
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)
        
        return {
            "success": True,
            "ticket": {
                "id": ticket_id,
                "title": ticket_request.title,
                "priority": ticket_request.priority,
                "status": "Open",
                "team": ticket_request.team,
                "created": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                "message": f"✓ Ticket {ticket_id} created successfully!"
            }
        }
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to create ticket"
        }


@router.put("/tickets/{ticket_id}")
def update_ticket_status(ticket_id: str, status: str, db: Session = Depends(get_db)):
    """Update ticket status (resolve, reopen, etc.)"""
    try:
        ticket = db.query(DimTicket).filter(DimTicket.ticket_id == ticket_id).first()
        if not ticket:
            return {"success": False, "error": "Ticket not found"}
        
        if status.lower() == "resolved":
            ticket.resolved_at = datetime.utcnow()
        elif status.lower() == "open":
            ticket.resolved_at = None
        
        db.commit()
        return {
            "success": True,
            "message": f"Ticket {ticket_id} status updated to {status}",
            "ticket_id": ticket_id
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}

