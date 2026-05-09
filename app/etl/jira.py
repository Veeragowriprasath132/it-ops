"""Real Jira connector (read-only). Returns empty list if MOCK_MODE=true."""
from __future__ import annotations
import time
from datetime import datetime, timedelta
from typing import List, Dict
import requests
from app.config import settings


ISO_IN = "%Y/%m/%d"  # for JQL


def _to_dt(v):
    """Parse Jira ISO 8601 timestamps robustly."""
    if not v:
        return None
    try:
        # Try dateutil if available
        from dateutil import parser
        return parser.parse(v)
    except Exception:
        try:
            # Fallback: Python 3.11+ fromisoformat
            return datetime.fromisoformat(v.replace("Z", "+00:00"))
        except Exception:
            return None


def fetch_jira_tickets(since=None) -> List[Dict]:
    """
    Fetch Jira issues created since `since`. 
    Returns mock data if MOCK_MODE=true, real API data otherwise.
    
    Real mode: hits /rest/api/3/search with pagination, rate-limit backoff.
    Extracts ticket_id, category (from components), resolved_at, assignee email, status.
    """
    if since is None:
        since = datetime.now() - timedelta(days=30)
    
    if settings.MOCK_MODE:
        # Mock data: 3 tickets
        tickets = [
            {
                "ticket_id": "JIRA-123",
                "source_system": "Jira",
                "project": "IT Support",
                "issue_type": "Incident",
                "priority": "High",
                "category": "Network",
                "created_at": datetime.now() - timedelta(days=5),
                "resolved_at": datetime.now() - timedelta(days=3),
                "assignee_email": "alice@example.com",
                "status": "Resolved",
                "sla_met": True,
                "first_response_minutes": 15.0,
                "resolution_minutes": 1440.0,  # 1 day
                "reopen_count": 0
            },
            {
                "ticket_id": "JIRA-124",
                "source_system": "Jira",
                "project": "IT Support",
                "issue_type": "Request",
                "priority": "Medium",
                "category": "Software",
                "created_at": datetime.now() - timedelta(days=10),
                "resolved_at": datetime.now() - timedelta(days=8),
                "assignee_email": "bob@example.com",
                "status": "Resolved",
                "sla_met": True,
                "first_response_minutes": 30.0,
                "resolution_minutes": 2880.0,  # 2 days
                "reopen_count": 1
            },
            {
                "ticket_id": "JIRA-125",
                "source_system": "Jira",
                "project": "IT Support",
                "issue_type": "Incident",
                "priority": "Critical",
                "category": "Hardware",
                "created_at": datetime.now() - timedelta(days=2),
                "resolved_at": None,
                "assignee_email": "charlie@example.com",
                "status": "In Progress",
                "sla_met": False,
                "first_response_minutes": 5.0,
                "resolution_minutes": None,
                "reopen_count": 0
            }
        ]
        return tickets
    
    # Real mode: call Jira API
    base = settings.JIRA_BASE_URL.rstrip("/")
    auth = (settings.JIRA_USER, settings.JIRA_API_TOKEN)
    jql = f'created >= "{since.strftime(ISO_IN)}" ORDER BY created DESC'
    start_at, max_results = 0, 100
    out: List[Dict] = []
    backoff = 1.0

    while True:
        params = {"jql": jql, "startAt": start_at, "maxResults": max_results}
        try:
            r = requests.get(f"{base}/rest/api/3/search", params=params, auth=auth, timeout=10)
            if r.status_code == 429:
                time.sleep(backoff)
                backoff = min(backoff * 2, 30)
                continue
            r.raise_for_status()
        except Exception as e:
            print(f"[Jira] Error fetching at offset {start_at}: {e}")
            break

        data = r.json()
        issues = data.get("issues", []) or []
        
        for issue in issues:
            f = issue.get("fields", {})
            comps = f.get("components") or []
            category = comps[0]["name"] if comps else "General"
            
            out.append({
                "ticket_id": issue.get("key"),
                "source_system": "jira",
                "project": (f.get("project") or {}).get("key"),
                "issue_type": (f.get("issuetype") or {}).get("name"),
                "priority": (f.get("priority") or {}).get("name"),
                "category": category,
                "created_at": _to_dt(f.get("created")),
                "resolved_at": _to_dt(f.get("resolutiondate")),
                "assignee_email": (f.get("assignee") or {}).get("emailAddress"),
                "status": (f.get("status") or {}).get("name") or "Open",
                "sla_met": True,  # refine later (JSM SLA fields)
                "first_response_minutes": None,  # refine later (SLA metrics)
                "resolution_minutes": None,
                "reopen_count": 0,
            })
        
        if len(issues) < max_results:
            break
        start_at += max_results
    
    print(f"[Jira] Fetched {len(out)} tickets")
    return out
