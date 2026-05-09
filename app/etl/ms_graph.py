from datetime import datetime, timedelta


def fetch_workload_for_date(day):
    """Mock MS Graph workload fetcher. Returns list of workload dicts for the day."""
    # Mock data: 2 employees' meetings
    workloads = [
        {
            "employee_id": "alice@example.com",
            "meetings_minutes": 120.0,  # 2 hours
            "emails_sent": 25,
            "focus_minutes": 300.0,  # 5 hours
            "github_commits": 0,  # Will be merged from GitHub
            "github_prs": 0,
            "jira_updates": 5
        },
        {
            "employee_id": "bob@example.com",
            "meetings_minutes": 90.0,  # 1.5 hours
            "emails_sent": 15,
            "focus_minutes": 360.0,  # 6 hours
            "github_commits": 0,
            "github_prs": 0,
            "jira_updates": 3
        }
    ]
    return workloads
