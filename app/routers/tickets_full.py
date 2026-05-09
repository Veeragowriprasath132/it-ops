from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
from pydantic import BaseModel, Field
from typing import List, Optional
from ..db import get_db
from ..models import DimTicket, Employee
from enum import Enum

# ==========================================
# PYDANTIC MODELS FOR VALIDATION
# ==========================================

class PriorityEnum(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

class StatusEnum(str, Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"

class CategoryEnum(str, Enum):
    BUG = "Bug"
    FEATURE = "Feature"
    ENHANCEMENT = "Enhancement"
    SUPPORT = "Support"
    INFRASTRUCTURE = "Infrastructure"
    SECURITY = "Security"
    DOCUMENTATION = "Documentation"
    OTHER = "Other"

class TicketInput(BaseModel):
    """Model for creating a ticket with user inputs"""
    title: str = Field(..., min_length=5, max_length=255, description="Ticket title")
    description: str = Field(default="", max_length=2000, description="Detailed description")
    priority: PriorityEnum = Field(default=PriorityEnum.MEDIUM, description="Priority level")
    category: CategoryEnum = Field(default=CategoryEnum.OTHER, description="Ticket category")
    team: str = Field(..., min_length=1, max_length=100, description="Team responsible")
    assignee: Optional[str] = Field(default=None, max_length=100, description="Assigned to")
    due_date: Optional[str] = Field(default=None, description="Due date (YYYY-MM-DD)")
    tags: Optional[List[str]] = Field(default=[], max_length=10, description="Tags for categorization")
    
    class Config:
        example = {
            "title": "Fix database connection timeout",
            "description": "Database queries timing out after 30 seconds",
            "priority": "High",
            "category": "Bug",
            "team": "Backend",
            "assignee": "John Dev",
            "due_date": "2026-04-25",
            "tags": ["database", "urgent"]
        }

class TicketResponse(BaseModel):
    """Response model for ticket"""
    ticket_id: str
    title: str
    description: str
    priority: str
    status: str
    category: str
    team: str
    assignee: Optional[str]
    created_at: datetime
    updated_at: datetime
    due_date: Optional[str]
    tags: Optional[str]
    
    class Config:
        from_attributes = True

class FilterCriteria(BaseModel):
    """Model for filtering tickets"""
    status: Optional[List[StatusEnum]] = Field(default=None, description="Filter by status")
    priority: Optional[List[PriorityEnum]] = Field(default=None, description="Filter by priority")
    category: Optional[List[CategoryEnum]] = Field(default=None, description="Filter by category")
    team: Optional[List[str]] = Field(default=None, description="Filter by team")
    assignee: Optional[List[str]] = Field(default=None, description="Filter by assignee")
    search: Optional[str] = Field(default=None, max_length=100, description="Search in title/description")
    date_from: Optional[str] = Field(default=None, description="From date (YYYY-MM-DD)")
    date_to: Optional[str] = Field(default=None, description="To date (YYYY-MM-DD)")
    sort_by: Optional[str] = Field(default="created_at", description="Sort field")
    sort_order: Optional[str] = Field(default="desc", description="Sort order: asc or desc")
    limit: int = Field(default=50, ge=1, le=1000, description="Number of results")
    offset: int = Field(default=0, ge=0, description="Pagination offset")

# ==========================================
# ROUTER SETUP
# ==========================================

router = APIRouter(prefix="/api/tickets", tags=["tickets"])

# ==========================================
# CREATE TICKET
# ==========================================

@router.post("/create", response_model=TicketResponse, status_code=201)
def create_ticket(
    ticket_input: TicketInput,
    db: Session = Depends(get_db)
):
    """
    Create a new ticket with user inputs.
    
    Validates all inputs and stores in database.
    Returns created ticket with generated ID.
    """
    try:
        # Generate unique ticket ID
        import uuid
        ticket_id = f"JIRA-{str(uuid.uuid4())[:8].upper()}"
        
        # Validate due date if provided
        due_date = None
        if ticket_input.due_date:
            try:
                due_date = datetime.strptime(ticket_input.due_date, "%Y-%m-%d").date()
                # Validate that due date is not in the past
                if due_date < datetime.now().date():
                    raise HTTPException(status_code=400, detail="Due date cannot be in the past")
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
        
        # Create ticket record
        new_ticket = DimTicket(
            ticket_id=ticket_id,
            title=ticket_input.title,
            priority=ticket_input.priority.value,
            team=ticket_input.team,
            category=ticket_input.category.value,
            status=StatusEnum.OPEN.value,  # New tickets start as Open
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_system="WebUI"
        )
        
        # Store additional fields if database supports them
        if hasattr(new_ticket, 'description'):
            new_ticket.description = ticket_input.description
        if hasattr(new_ticket, 'assignee'):
            new_ticket.assignee = ticket_input.assignee
        if hasattr(new_ticket, 'due_date'):
            new_ticket.due_date = due_date
        if hasattr(new_ticket, 'tags'):
            new_ticket.tags = ",".join(ticket_input.tags) if ticket_input.tags else None
        
        # Save to database
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)
        
        return TicketResponse.from_orm(new_ticket)
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create ticket: {str(e)}")

# ==========================================
# GET ALL TICKETS (WITH FILTERING & PAGINATION)
# ==========================================

@router.get("/list", response_model=dict)
def list_tickets(
    status: Optional[str] = Query(None, description="Filter by status (comma-separated)"),
    priority: Optional[str] = Query(None, description="Filter by priority (comma-separated)"),
    category: Optional[str] = Query(None, description="Filter by category (comma-separated)"),
    team: Optional[str] = Query(None, description="Filter by team (comma-separated)"),
    assignee: Optional[str] = Query(None, description="Filter by assignee (comma-separated)"),
    search: Optional[str] = Query(None, description="Search in title/description"),
    date_from: Optional[str] = Query(None, description="From date (YYYY-MM-DD)"),
    date_to: Optional[str] = Query(None, description="To date (YYYY-MM-DD)"),
    sort_by: str = Query("created_at", description="Sort by field"),
    sort_order: str = Query("desc", description="Sort order: asc or desc"),
    limit: int = Query(50, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    List tickets with advanced filtering, searching, and sorting.
    
    Returns: {
        "total": total_count,
        "tickets": [...],
        "filters_applied": {...},
        "page_info": {...}
    }
    """
    try:
        # Start with base query
        query = db.query(DimTicket)
        
        # Apply filters
        filters_applied = {}
        
        # Status filter
        if status:
            status_list = [s.strip() for s in status.split(",")]
            query = query.filter(DimTicket.status.in_(status_list))
            filters_applied["status"] = status_list
        
        # Priority filter
        if priority:
            priority_list = [p.strip() for p in priority.split(",")]
            query = query.filter(DimTicket.priority.in_(priority_list))
            filters_applied["priority"] = priority_list
        
        # Category filter
        if category:
            category_list = [c.strip() for c in category.split(",")]
            query = query.filter(DimTicket.category.in_(category_list))
            filters_applied["category"] = category_list
        
        # Team filter
        if team:
            team_list = [t.strip() for t in team.split(",")]
            query = query.filter(DimTicket.team.in_(team_list))
            filters_applied["team"] = team_list
        
        # Assignee filter (if field exists)
        if assignee and hasattr(DimTicket, 'assignee'):
            assignee_list = [a.strip() for a in assignee.split(",")]
            query = query.filter(DimTicket.assignee.in_(assignee_list))
            filters_applied["assignee"] = assignee_list
        
        # Search filter
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    DimTicket.title.ilike(search_term),
                    DimTicket.ticket_id.ilike(search_term)
                )
            )
            filters_applied["search"] = search
        
        # Date range filter
        if date_from:
            try:
                date_from_obj = datetime.strptime(date_from, "%Y-%m-%d")
                query = query.filter(DimTicket.created_at >= date_from_obj)
                filters_applied["date_from"] = date_from
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid date_from format")
        
        if date_to:
            try:
                date_to_obj = datetime.strptime(date_to, "%Y-%m-%d")
                # Add 1 day to include all records on that day
                date_to_obj = date_to_obj + timedelta(days=1)
                query = query.filter(DimTicket.created_at < date_to_obj)
                filters_applied["date_to"] = date_to
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid date_to format")
        
        # Get total count before pagination
        total_count = query.count()
        
        # Apply sorting
        sort_field = getattr(DimTicket, sort_by, DimTicket.created_at)
        if sort_order.lower() == "asc":
            query = query.order_by(sort_field.asc())
        else:
            query = query.order_by(sort_field.desc())
        
        filters_applied["sort_by"] = sort_by
        filters_applied["sort_order"] = sort_order
        
        # Apply pagination
        tickets = query.offset(offset).limit(limit).all()
        
        # Convert to response format
        tickets_data = [
            {
                "ticket_id": t.ticket_id,
                "title": t.title,
                "priority": t.priority,
                "status": t.status,
                "category": t.category,
                "team": t.team,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "updated_at": t.updated_at.isoformat() if t.updated_at else None,
            }
            for t in tickets
        ]
        
        return {
            "total": total_count,
            "tickets": tickets_data,
            "filters_applied": filters_applied,
            "page_info": {
                "limit": limit,
                "offset": offset,
                "returned": len(tickets_data),
                "total_pages": (total_count + limit - 1) // limit
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve tickets: {str(e)}")

# ==========================================
# GET SINGLE TICKET
# ==========================================

@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: str, db: Session = Depends(get_db)):
    """Get details of a specific ticket"""
    ticket = db.query(DimTicket).filter(DimTicket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    
    return TicketResponse.from_orm(ticket)

# ==========================================
# UPDATE TICKET
# ==========================================

class TicketUpdate(BaseModel):
    """Model for updating ticket fields"""
    status: Optional[StatusEnum] = None
    priority: Optional[PriorityEnum] = None
    assignee: Optional[str] = None
    description: Optional[str] = None

@router.put("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: str,
    update_data: TicketUpdate,
    db: Session = Depends(get_db)
):
    """Update ticket status, priority, or assignee"""
    ticket = db.query(DimTicket).filter(DimTicket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    
    try:
        # Update fields
        if update_data.status:
            ticket.status = update_data.status.value
        if update_data.priority:
            ticket.priority = update_data.priority.value
        if update_data.assignee and hasattr(ticket, 'assignee'):
            ticket.assignee = update_data.assignee
        if update_data.description and hasattr(ticket, 'description'):
            ticket.description = update_data.description
        
        ticket.updated_at = datetime.now()
        
        db.commit()
        db.refresh(ticket)
        
        return TicketResponse.from_orm(ticket)
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update ticket: {str(e)}")

# ==========================================
# GET FILTER OPTIONS
# ==========================================

@router.get("/options/all", response_model=dict)
def get_filter_options(db: Session = Depends(get_db)):
    """Get available options for all filters (for dropdown population)"""
    try:
        # Get unique values for each filterable field
        statuses = db.query(DimTicket.status).distinct().all()
        priorities = db.query(DimTicket.priority).distinct().all()
        categories = db.query(DimTicket.category).distinct().all()
        teams = db.query(DimTicket.team).distinct().all()
        
        return {
            "statuses": [s[0] for s in statuses if s[0]],
            "priorities": [p[0] for p in priorities if p[0]],
            "categories": [c[0] for c in categories if c[0]],
            "teams": [t[0] for t in teams if t[0]],
            "predefined": {
                "statuses": [s.value for s in StatusEnum],
                "priorities": [p.value for p in PriorityEnum],
                "categories": [c.value for c in CategoryEnum],
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get filter options: {str(e)}")

# ==========================================
# DELETE TICKET
# ==========================================

@router.delete("/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: str, db: Session = Depends(get_db)):
    """Delete a ticket (soft delete by marking as closed)"""
    ticket = db.query(DimTicket).filter(DimTicket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    
    try:
        # Soft delete: mark as closed
        ticket.status = StatusEnum.CLOSED.value
        ticket.updated_at = datetime.now()
        
        db.commit()
        return None
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete ticket: {str(e)}")
