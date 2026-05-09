"""Real ServiceNow connector (read-only). Returns empty list if MOCK_MODE=true."""
from __future__ import annotations
from datetime import datetime, timedelta
from typing import List, Dict
import requests
from app.config import settings


def fetch_servicenow_incidents(since=None) -> List[Dict]:
    """
    Fetch ServiceNow incidents created since `since`. 
    Returns mock data if MOCK_MODE=true, real API data otherwise.
    
    Real mode: hits /api/now/table/incident with pagination.
    Extracts ticket_id (number), category, priority, resolved_at, status.
    """
    if since is None:
        since = datetime.now() - timedelta(days=30)
    
    if settings.MOCK_MODE:
        # Mock data: 2 incidents
        incidents = [
            {
                "ticket_id": "INC001234",
                "source_system": "ServiceNow",
                "project": "Global IT",
                "issue_type": "Incident",
                "priority": "2 - High",
                "category": "Application",
                "created_at": datetime.now() - timedelta(days=7),
                "resolved_at": datetime.now() - timedelta(days=5),
                "assignee_email": "diana@example.com",
                "status": "Resolved",
                "sla_met": True,
                "first_response_minutes": 20.0,
                "resolution_minutes": 2880.0,
                "reopen_count": 0
            },
            {
                "ticket_id": "INC001235",
                "source_system": "ServiceNow",
                "project": "Global IT",
                "issue_type": "Incident",
                "priority": "1 - Critical",
                "category": "Infrastructure",
                "created_at": datetime.now() - timedelta(days=1),
                "resolved_at": None,
                "assignee_email": "eve@example.com",
                "status": "Open",
                "sla_met": False,
                "first_response_minutes": 10.0,
                "resolution_minutes": None,
                "reopen_count": 0
            }
        ]
        return incidents
    
    # Real mode: call ServiceNow API
    base = settings.SNOW_BASE_URL.rstrip("/")
    auth = (settings.SNOW_USER, settings.SNOW_PASSWORD)
    out: List[Dict] = []
    offset, limit = 0, 100

    while True:
        params = {
            "sysparm_query": f"sys_created_on>={since.strftime('%Y-%m-%d')}",
            "sysparm_limit": limit,
            "sysparm_offset": offset,
            "sysparm_fields": "number,short_description,category,priority,sys_created_on,closed_at,assigned_to"
        }
        try:
            r = requests.get(f"{base}/api/now/table/incident", params=params, auth=auth, timeout=10)
            r.raise_for_status()
        except Exception as e:
            print(f"[ServiceNow] Error fetching at offset {offset}: {e}")
            break

        items = r.json().get("result", []) or []
        
        for row in items:
            out.append({
                "ticket_id": row.get("number"),
                "source_system": "servicenow",
                "project": "ITSM",
                "issue_type": "Incident",
                "priority": row.get("priority"),
                "category": row.get("category") or "General",
                "created_at": row.get("sys_created_on"),
                "resolved_at": row.get("closed_at"),
                "assignee_email": None,  # could map via sys_user later
                "status": "Resolved" if row.get("closed_at") else "Open",
                "sla_met": True,  # refine later via task_sla table
                "first_response_minutes": None,
                "resolution_minutes": None,
                "reopen_count": 0,
            })
        
        if len(items) < limit:
            break
        offset += limit
    
    print(f"[ServiceNow] Fetched {len(out)} incidents")
    return out
