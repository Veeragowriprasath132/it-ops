"""Tests for ingestion mapping and pagination logic."""
from datetime import datetime
from unittest.mock import Mock, patch
import pytest


def test_jira_mock_mode():
    """Verify Jira returns mock data in MOCK_MODE=true."""
    from app.etl.jira import fetch_jira_tickets
    tickets = fetch_jira_tickets(datetime(2025, 12, 1))
    assert len(tickets) == 3
    assert tickets[0]["ticket_id"] == "JIRA-123"
    assert tickets[0]["category"] == "Network"


def test_jira_mapping_structure():
    """Verify Jira ticket structure matches expected schema."""
    from app.etl.jira import fetch_jira_tickets
    tickets = fetch_jira_tickets()
    for ticket in tickets:
        assert "ticket_id" in ticket
        assert "source_system" in ticket
        assert "category" in ticket
        assert "created_at" in ticket
        assert "resolved_at" in ticket
        assert ticket["source_system"] == "Jira"


def test_servicenow_mock_mode():
    """Verify ServiceNow returns mock data in MOCK_MODE=true."""
    from app.etl.servicenow import fetch_servicenow_incidents
    incidents = fetch_servicenow_incidents(datetime(2025, 12, 1))
    assert len(incidents) == 2
    assert incidents[0]["ticket_id"] == "INC001234"
    assert incidents[0]["source_system"] == "ServiceNow"


def test_servicenow_mapping_structure():
    """Verify ServiceNow incident structure matches expected schema."""
    from app.etl.servicenow import fetch_servicenow_incidents
    incidents = fetch_servicenow_incidents()
    for incident in incidents:
        assert "ticket_id" in incident
        assert "source_system" in incident
        assert "category" in incident
        assert "created_at" in incident


@patch("requests.get")
def test_jira_pagination_mock(mock_get):
    """Verify Jira pagination logic stops after partial page."""
    from app.etl.jira import fetch_jira_tickets
    
    # Mock responses: first page with 2 items (< 100), then should stop
    mock_get.return_value = Mock(
        status_code=200,
        json=lambda: {
            "issues": [
                {
                    "key": "TEST-1",
                    "fields": {
                        "project": {"key": "TST"},
                        "issuetype": {"name": "Task"},
                        "priority": {"name": "Low"},
                        "components": [{"name": "API"}],
                        "created": "2025-12-20T09:00:00.000+0000",
                        "resolutiondate": None,
                        "assignee": {"emailAddress": "test@example.com"},
                        "status": {"name": "Open"}
                    }
                },
                {
                    "key": "TEST-2",
                    "fields": {
                        "project": {"key": "TST"},
                        "issuetype": {"name": "Task"},
                        "priority": {"name": "Low"},
                        "components": [],
                        "created": "2025-12-19T10:00:00.000+0000",
                        "resolutiondate": None,
                        "assignee": None,
                        "status": {"name": "Open"}
                    }
                }
            ]
        }
    )
    
    # Set MOCK_MODE=false to trigger real API path
    with patch("app.config.settings.mock_mode", False):
        with patch("app.config.settings.jira_base_url", "http://test.atlassian.net"):
            with patch("app.config.settings.jira_user", "user"):
                with patch("app.config.settings.jira_api_token", "token"):
                    tickets = fetch_jira_tickets(datetime(2025, 12, 1))
    
    # Verify pagination stopped (only called once with startAt=0)
    assert mock_get.call_count == 1
    call_args = mock_get.call_args
    assert "startAt" in call_args.kwargs.get("params", {})
    assert call_args.kwargs["params"]["startAt"] == 0


@patch("requests.get")
def test_servicenow_pagination_mock(mock_get):
    """Verify ServiceNow pagination logic stops after empty result."""
    from app.etl.servicenow import fetch_servicenow_incidents
    
    call_count = [0]
    
    def mock_get_side_effect(*args, **kwargs):
        call_count[0] += 1
        if call_count[0] == 1:
            return Mock(
                status_code=200,
                json=lambda: {
                    "result": [
                        {"number": "INC001", "category": "Network", "sys_created_on": "2025-12-18", "closed_at": None},
                        {"number": "INC002", "category": "Hardware", "sys_created_on": "2025-12-17", "closed_at": None}
                    ]
                }
            )
        else:
            return Mock(status_code=200, json=lambda: {"result": []})
    
    mock_get.side_effect = mock_get_side_effect
    
    with patch("app.config.settings.mock_mode", False):
        with patch("app.config.settings.snow_base_url", "http://test.service-now.com"):
            with patch("app.config.settings.snow_user", "user"):
                with patch("app.config.settings.snow_password", "pass"):
                    incidents = fetch_servicenow_incidents(datetime(2025, 12, 1))
    
    # Should paginate once, see 2 items, then call again and get 0 (stops)
    assert len(incidents) == 2
    assert incidents[0]["ticket_id"] == "INC001"
