from datetime import datetime, timedelta


def fetch_github_activity(day):
    """Mock GitHub activity fetcher. Returns list of activity dicts for the day."""
    # Mock data: commits and PRs for employees
    activities = [
        {
            "employee_id": "alice@example.com",
            "github_commits": 3,
            "github_prs": 1
        },
        {
            "employee_id": "bob@example.com",
            "github_commits": 5,
            "github_prs": 2
        }
    ]
    return activities
