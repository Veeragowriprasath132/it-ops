"""
SLA Compliance Service
Tracks and calculates SLA metrics for IT tickets
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
from enum import Enum
import json


class SeverityLevel(str, Enum):
    """Ticket severity levels with SLA response times"""
    CRITICAL = "critical"      # Response: 1 hour, Resolution: 4 hours
    HIGH = "high"              # Response: 4 hours, Resolution: 12 hours
    MEDIUM = "medium"          # Response: 8 hours, Resolution: 24 hours
    LOW = "low"                # Response: 24 hours, Resolution: 72 hours


class SLAMetrics:
    """SLA metrics for different severity levels (in hours)"""
    
    SLA_DEFINITIONS = {
        SeverityLevel.CRITICAL: {
            "response_time": 1,      # Must respond within 1 hour
            "resolution_time": 4,    # Must resolve within 4 hours
            "escalation_hours": 2
        },
        SeverityLevel.HIGH: {
            "response_time": 4,      # Must respond within 4 hours
            "resolution_time": 12,   # Must resolve within 12 hours
            "escalation_hours": 6
        },
        SeverityLevel.MEDIUM: {
            "response_time": 8,      # Must respond within 8 hours
            "resolution_time": 24,   # Must resolve within 24 hours
            "escalation_hours": 12
        },
        SeverityLevel.LOW: {
            "response_time": 24,     # Must respond within 24 hours
            "resolution_time": 72,   # Must resolve within 72 hours
            "escalation_hours": 48
        }
    }


class SLACalculator:
    """Calculate SLA compliance for tickets"""
    
    @staticmethod
    def calculate_sla_compliance(ticket: Dict) -> Dict:
        """
        Calculate SLA compliance metrics for a ticket
        
        Args:
            ticket: Ticket data with created_at, first_response_at, resolved_at
            
        Returns:
            Dictionary with SLA metrics and compliance status
        """
        severity = SeverityLevel(ticket.get("severity", "medium").lower())
        sla_def = SLAMetrics.SLA_DEFINITIONS[severity]
        
        # Parse created_at safely
        created_str = str(ticket["created_at"]).replace('Z', '+00:00')
        try:
            created_at = datetime.fromisoformat(created_str)
        except:
            created_at = datetime.now()
        
        # Make it naive if it's aware (remove timezone)
        if created_at.tzinfo is not None:
            created_at = created_at.replace(tzinfo=None)
        
        # Calculate response time SLA
        response_sla = SLACalculator._calculate_response_sla(ticket, sla_def, created_at)
        
        # Calculate resolution time SLA
        resolution_sla = SLACalculator._calculate_resolution_sla(ticket, sla_def, created_at)
        
        # Overall compliance
        overall_compliant = response_sla["compliant"] and resolution_sla["compliant"]
        
        return {
            "severity": severity.value,
            "response_sla": response_sla,
            "resolution_sla": resolution_sla,
            "overall_compliant": overall_compliant,
            "compliance_percentage": 100 if overall_compliant else 50,
            "priority_color": SLACalculator._get_priority_color(severity),
            "risk_level": "green" if overall_compliant else "red"
        }
    
    @staticmethod
    def _calculate_response_sla(ticket: Dict, sla_def: Dict, created_at: datetime) -> Dict:
        """Calculate response time SLA"""
        first_response_at = ticket.get("first_response_at")
        response_hours = sla_def["response_time"]
        
        if not first_response_at:
            # Still waiting for first response
            now = datetime.now()
            hours_elapsed = (now - created_at).total_seconds() / 3600
            compliant = hours_elapsed < response_hours
            return {
                "target_hours": response_hours,
                "hours_elapsed": hours_elapsed,
                "compliant": compliant,
                "status": "on_track" if compliant else "breached",
                "hours_remaining": max(0, response_hours - hours_elapsed)
            }
        else:
            # First response received
            response_str = str(first_response_at).replace('Z', '+00:00')
            try:
                first_response_dt = datetime.fromisoformat(response_str)
            except:
                first_response_dt = datetime.now()
            
            # Make naive if aware
            if first_response_dt.tzinfo is not None:
                first_response_dt = first_response_dt.replace(tzinfo=None)
            
            hours_to_respond = (first_response_dt - created_at).total_seconds() / 3600
            compliant = hours_to_respond <= response_hours
            return {
                "target_hours": response_hours,
                "hours_elapsed": hours_to_respond,
                "compliant": compliant,
                "status": "met" if compliant else "breached",
                "hours_remaining": max(0, response_hours - hours_to_respond)
            }
    
    @staticmethod
    def _calculate_resolution_sla(ticket: Dict, sla_def: Dict, created_at: datetime) -> Dict:
        """Calculate resolution time SLA"""
        resolved_at = ticket.get("resolved_at")
        resolution_hours = sla_def["resolution_time"]
        
        if not resolved_at:
            # Still waiting for resolution
            now = datetime.now()
            hours_elapsed = (now - created_at).total_seconds() / 3600
            compliant = hours_elapsed < resolution_hours
            return {
                "target_hours": resolution_hours,
                "hours_elapsed": hours_elapsed,
                "compliant": compliant,
                "status": "on_track" if compliant else "breached",
                "hours_remaining": max(0, resolution_hours - hours_elapsed),
                "percentage_complete": min(100, (hours_elapsed / resolution_hours) * 100)
            }
        else:
            # Ticket resolved
            resolved_str = str(resolved_at).replace('Z', '+00:00')
            try:
                resolved_dt = datetime.fromisoformat(resolved_str)
            except:
                resolved_dt = datetime.now()
            
            # Make naive if aware
            if resolved_dt.tzinfo is not None:
                resolved_dt = resolved_dt.replace(tzinfo=None)
            
            hours_to_resolve = (resolved_dt - created_at).total_seconds() / 3600
            compliant = hours_to_resolve <= resolution_hours
            return {
                "target_hours": resolution_hours,
                "hours_elapsed": hours_to_resolve,
                "compliant": compliant,
                "status": "met" if compliant else "breached",
                "hours_remaining": 0,
                "percentage_complete": 100
            }
    
    @staticmethod
    def _get_priority_color(severity: SeverityLevel) -> str:
        """Get color coding for severity"""
        color_map = {
            SeverityLevel.CRITICAL: "#FF0000",  # Red
            SeverityLevel.HIGH: "#FF6600",      # Orange
            SeverityLevel.MEDIUM: "#FFCC00",    # Yellow
            SeverityLevel.LOW: "#00CC00"        # Green
        }
        return color_map.get(severity, "#999999")


class SLADashboard:
    """Generate SLA metrics for dashboard"""
    
    @staticmethod
    def calculate_team_sla_metrics(tickets: List[Dict]) -> Dict:
        """
        Calculate aggregate SLA metrics for a team
        
        Args:
            tickets: List of ticket dictionaries
            
        Returns:
            Dashboard metrics dictionary
        """
        if not tickets:
            return {
                "total_tickets": 0,
                "compliant_tickets": 0,
                "breached_tickets": 0,
                "compliance_percentage": 100,
                "average_resolution_time": 0,
                "critical_tickets": 0,
                "critical_breached": 0,
                "status": "No tickets"
            }
        
        compliant = 0
        breached = 0
        resolution_times = []
        critical_count = 0
        critical_breached_count = 0
        
        for ticket in tickets:
            sla = SLACalculator.calculate_sla_compliance(ticket)
            
            if sla["overall_compliant"]:
                compliant += 1
            else:
                breached += 1
            
            if sla["resolution_sla"]["status"] in ["met", "on_track"]:
                resolution_times.append(sla["resolution_sla"]["hours_elapsed"])
            
            if ticket.get("severity", "medium").lower() == "critical":
                critical_count += 1
                if not sla["overall_compliant"]:
                    critical_breached_count += 1
        
        compliance_percentage = (compliant / len(tickets)) * 100 if tickets else 0
        avg_resolution = sum(resolution_times) / len(resolution_times) if resolution_times else 0
        
        return {
            "total_tickets": len(tickets),
            "compliant_tickets": compliant,
            "breached_tickets": breached,
            "compliance_percentage": round(compliance_percentage, 2),
            "average_resolution_time": round(avg_resolution, 2),
            "critical_tickets": critical_count,
            "critical_breached": critical_breached_count,
            "status": "✓ Compliant" if compliance_percentage >= 90 else "✗ At Risk",
            "status_color": "green" if compliance_percentage >= 90 else "red"
        }
    
    @staticmethod
    def calculate_severity_distribution(tickets: List[Dict]) -> Dict:
        """Calculate ticket distribution by severity"""
        distribution = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        for ticket in tickets:
            severity = ticket.get("severity", "medium").lower()
            if severity in distribution:
                distribution[severity] += 1
        
        total = sum(distribution.values())
        if total > 0:
            return {
                k: {"count": v, "percentage": round((v/total)*100, 1)} 
                for k, v in distribution.items()
            }
        return distribution
    
    @staticmethod
    def get_breached_tickets(tickets: List[Dict]) -> List[Dict]:
        """Get list of SLA-breached tickets"""
        breached = []
        for ticket in tickets:
            sla = SLACalculator.calculate_sla_compliance(ticket)
            if not sla["overall_compliant"]:
                ticket_with_sla = ticket.copy()
                ticket_with_sla["sla_status"] = sla
                breached.append(ticket_with_sla)
        
        # Sort by severity (critical first)
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        breached.sort(key=lambda t: severity_order.get(t.get("severity", "medium").lower(), 4))
        
        return breached
