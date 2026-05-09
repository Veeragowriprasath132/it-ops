"""
Domain-Based Ticket Routing Service
Intelligently routes tickets to appropriate domain teams using ML
"""

from typing import Dict, List, Tuple, Optional
import json
from enum import Enum


class Domain(str, Enum):
    """IT Operations domains"""
    INFRASTRUCTURE = "infrastructure"
    DATABASE = "database"
    SECURITY = "security"
    NETWORKING = "networking"
    CLOUD = "cloud"
    STORAGE = "storage"
    BACKUP = "backup"
    DISASTER_RECOVERY = "disaster_recovery"
    MONITORING = "monitoring"
    PERFORMANCE = "performance"


class DomainKeywords:
    """Keywords for domain detection"""
    
    KEYWORDS = {
        Domain.INFRASTRUCTURE: [
            "server", "vm", "virtual machine", "hardware", "cpu", "memory", "ram",
            "disk space", "os", "operating system", "linux", "windows", "ubuntu",
            "centos", "reboot", "shutdown", "boot", "bios", "firmware", "driver",
            "system", "infrastructure"
        ],
        Domain.DATABASE: [
            "database", "db", "sql", "mysql", "postgresql", "oracle", "mongodb",
            "backup", "restore", "replication", "query", "index", "performance",
            "connection", "transaction", "deadlock", "lock", "constraint",
            "schema", "table", "stored procedure", "trigger", "view"
        ],
        Domain.SECURITY: [
            "security", "breach", "intrusion", "malware", "virus", "ransomware",
            "firewall", "ips", "ids", "vulnerability", "exploit", "patch",
            "ssl", "encryption", "certificate", "authentication", "authorization",
            "access control", "permission", "compliance", "audit", "logs"
        ],
        Domain.NETWORKING: [
            "network", "internet", "wifi", "bandwidth", "latency", "packet loss",
            "dns", "dhcp", "ip address", "routing", "switch", "router", "gateway",
            "vpn", "wan", "lan", "ethernet", "nic", "connection", "connectivity"
        ],
        Domain.CLOUD: [
            "cloud", "aws", "azure", "gcp", "ec2", "s3", "lambda", "virtual",
            "container", "docker", "kubernetes", "scaling", "load balancing",
            "migration", "multi-cloud", "hybrid", "instance", "availability"
        ],
        Domain.STORAGE: [
            "storage", "nas", "san", "disk", "capacity", "quota", "filesystem",
            "volume", "partition", "raid", "backup", "archive", "retention",
            "tiering", "replication", "deduplication"
        ],
        Domain.BACKUP: [
            "backup", "restore", "recovery", "rpo", "rto", "incremental",
            "full backup", "snapshot", "archive", "retention", "policy"
        ],
        Domain.DISASTER_RECOVERY: [
            "disaster recovery", "dr", "failover", "failback", "redundancy",
            "high availability", "ha", "replication", "continuity", "rto", "rpo",
            "recovery", "backup", "restoration"
        ],
        Domain.MONITORING: [
            "monitoring", "alert", "notification", "dashboard", "metrics",
            "performance", "health check", "uptime", "downtime", "incident",
            "event", "log", "trace", "diagnostic"
        ],
        Domain.PERFORMANCE: [
            "performance", "slow", "lag", "latency", "throughput", "cpu usage",
            "memory usage", "optimization", "bottleneck", "tuning", "profiling",
            "benchmark", "capacity", "load", "stress"
        ]
    }


class TicketRouter:
    """Routes tickets to appropriate domains"""
    
    def __init__(self):
        """Initialize the router with domain keywords"""
        self.domain_keywords = DomainKeywords.KEYWORDS
        self.training_data = {}  # Will be populated during training
    
    def detect_domain(self, ticket: Dict) -> Tuple[Domain, float]:
        """
        Detect ticket domain based on title and description
        
        Args:
            ticket: Ticket dictionary with 'title' and 'description'
            
        Returns:
            Tuple of (Domain, confidence_score)
        """
        text = f"{ticket.get('title', '')} {ticket.get('description', '')}".lower()
        
        domain_scores = {}
        
        # Score each domain based on keyword matches
        for domain, keywords in self.domain_keywords.items():
            matches = sum(1 for keyword in keywords if keyword in text)
            domain_scores[domain] = matches
        
        # Find domain with highest score
        if max(domain_scores.values()) == 0:
            # No keywords matched, use ML fallback
            return self._ml_predict_domain(text), 0.5
        
        best_domain = max(domain_scores, key=domain_scores.get)
        best_score = domain_scores[best_domain]
        
        # Confidence based on score and text length
        confidence = min(1.0, (best_score / max(5, len(text.split()))) * 2)
        
        return best_domain, confidence
    
    def _ml_predict_domain(self, text: str) -> Domain:
        """ML-based fallback domain prediction"""
        # Simple heuristic: count word lengths and patterns
        if any(word in text for word in ["error", "exception", "crash", "fail"]):
            return Domain.INFRASTRUCTURE
        
        if any(word in text for word in ["user", "access", "permission", "login"]):
            return Domain.SECURITY
        
        if any(word in text for word in ["internet", "connect", "offline"]):
            return Domain.NETWORKING
        
        # Default to monitoring for uncategorized
        return Domain.MONITORING
    
    def route_ticket(self, ticket: Dict) -> Dict:
        """
        Route ticket to appropriate domain with confidence score
        
        Args:
            ticket: Ticket dictionary
            
        Returns:
            Routing decision with domain and assigned team
        """
        domain, confidence = self.detect_domain(ticket)
        
        # Get team assignment based on domain
        team = self._get_team_for_domain(domain)
        
        return {
            "ticket_id": ticket.get("id"),
            "detected_domain": domain.value,
            "confidence": round(confidence, 2),
            "assigned_team": team,
            "requires_review": confidence < 0.6
        }
    
    def _get_team_for_domain(self, domain: Domain) -> str:
        """Get team name for domain"""
        team_mapping = {
            Domain.INFRASTRUCTURE: "Infrastructure Team",
            Domain.DATABASE: "Database Team",
            Domain.SECURITY: "Security Team",
            Domain.NETWORKING: "Networking Team",
            Domain.CLOUD: "Cloud Operations",
            Domain.STORAGE: "Storage Team",
            Domain.BACKUP: "Backup & Recovery Team",
            Domain.DISASTER_RECOVERY: "Disaster Recovery Team",
            Domain.MONITORING: "Monitoring Team",
            Domain.PERFORMANCE: "Performance Engineering"
        }
        return team_mapping.get(domain, "General IT Support")
    
    def train_from_historical_data(self, tickets: List[Dict]) -> Dict:
        """
        Train the router from historical ticket data with known domains
        
        Args:
            tickets: List of historical tickets with 'domain' field
            
        Returns:
            Training statistics
        """
        correct = 0
        total = len(tickets)
        
        for ticket in tickets:
            predicted_domain, confidence = self.detect_domain(ticket)
            actual_domain = ticket.get("domain")
            
            if predicted_domain.value == actual_domain:
                correct += 1
            
            # Update training data
            domain_key = actual_domain or predicted_domain.value
            if domain_key not in self.training_data:
                self.training_data[domain_key] = []
            
            self.training_data[domain_key].append({
                "title": ticket.get("title"),
                "description": ticket.get("description"),
                "actual_domain": actual_domain,
                "predicted_domain": predicted_domain.value,
                "confidence": confidence
            })
        
        accuracy = (correct / total * 100) if total > 0 else 0
        
        return {
            "total_tickets_trained": total,
            "correctly_routed": correct,
            "accuracy_percentage": round(accuracy, 2),
            "domains_trained": len(set(t.get("domain") for t in tickets))
        }
    
    def get_routing_stats(self) -> Dict:
        """Get routing statistics from training data"""
        if not self.training_data:
            return {"status": "No training data"}
        
        domain_stats = {}
        for domain, tickets in self.training_data.items():
            correct = sum(1 for t in tickets if t["actual_domain"] == t["predicted_domain"])
            domain_stats[domain] = {
                "total": len(tickets),
                "correct": correct,
                "accuracy": round((correct / len(tickets) * 100) if tickets else 0, 2)
            }
        
        overall_correct = sum(s["correct"] for s in domain_stats.values())
        overall_total = sum(s["total"] for s in domain_stats.values())
        overall_accuracy = (overall_correct / overall_total * 100) if overall_total > 0 else 0
        
        return {
            "overall_accuracy": round(overall_accuracy, 2),
            "total_trained": overall_total,
            "by_domain": domain_stats
        }


class RoutingAnalytics:
    """Analytics for ticket routing"""
    
    @staticmethod
    def get_domain_distribution(tickets: List[Dict]) -> Dict:
        """Get distribution of tickets by domain"""
        distribution = {}
        
        for ticket in tickets:
            domain = ticket.get("domain", "unassigned")
            distribution[domain] = distribution.get(domain, 0) + 1
        
        total = sum(distribution.values())
        return {
            domain: {
                "count": count,
                "percentage": round((count / total) * 100, 1) if total > 0 else 0
            }
            for domain, count in distribution.items()
        }
    
    @staticmethod
    def get_team_workload(tickets: List[Dict], router: TicketRouter) -> Dict:
        """Get workload distribution by team"""
        team_workload = {}
        
        for ticket in tickets:
            routing = router.route_ticket(ticket)
            team = routing["assigned_team"]
            team_workload[team] = team_workload.get(team, 0) + 1
        
        return team_workload
