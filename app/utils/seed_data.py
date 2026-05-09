"""
Seed Data Generator
Creates realistic demo data with tickets across all domains
"""

from datetime import datetime, timedelta
from typing import List, Dict
import random
import json


class SeedDataGenerator:
    """Generate realistic IT ticket data for demo"""
    
    TICKET_TEMPLATES = {
        "infrastructure": [
            {
                "title": "Server memory exhausted on PROD-APP-01",
                "description": "Memory usage at 98% on production application server. OOM killer triggered multiple times. Need immediate investigation and scaling.",
                "severity": "critical",
                "domain": "infrastructure"
            },
            {
                "title": "Disk space low on file server",
                "description": "File server /data partition at 92% capacity. Affecting backup operations. Need cleanup or expansion.",
                "severity": "high",
                "domain": "infrastructure"
            },
            {
                "title": "VM CPU throttling during peak hours",
                "description": "Multiple VMs showing high CPU throttling between 2-4 PM UTC. Performance degradation reported.",
                "severity": "high",
                "domain": "infrastructure"
            },
            {
                "title": "Hypervisor firmware update required",
                "description": "Critical firmware patches available for ESXi hosts. Affects VM stability and security.",
                "severity": "medium",
                "domain": "infrastructure"
            }
        ],
        "database": [
            {
                "title": "Database replication lag exceeding threshold",
                "description": "Primary DB at 10GB replication lag to standby. Master-slave sync at 45 seconds behind. Monitor replication threads.",
                "severity": "critical",
                "domain": "database"
            },
            {
                "title": "Slow query blocking transaction log",
                "description": "Long-running query locking critical tables. Transaction log growing. Need query optimization.",
                "severity": "high",
                "domain": "database"
            },
            {
                "title": "Backup job failed - space insufficient",
                "description": "Nightly database backup failed due to insufficient backup storage. Archive older backups.",
                "severity": "high",
                "domain": "database"
            },
            {
                "title": "Index fragmentation needs rebuild",
                "description": "Several production indexes over 60% fragmented. Performance degradation detected.",
                "severity": "medium",
                "domain": "database"
            }
        ],
        "security": [
            {
                "title": "Multiple failed login attempts detected",
                "description": "Suspicious activity: 500+ failed SSH login attempts from foreign IPs. Possible brute force attack.",
                "severity": "critical",
                "domain": "security"
            },
            {
                "title": "SSL certificate expiring in 7 days",
                "description": "Production API SSL certificate expires 2026-05-11. Renewal required immediately.",
                "severity": "high",
                "domain": "security"
            },
            {
                "title": "Firewall rule review pending compliance",
                "description": "Annual security audit requires firewall rule review. 200+ rules need validation.",
                "severity": "medium",
                "domain": "security"
            },
            {
                "title": "Antivirus signature update delayed",
                "description": "AV engine update failed on 30% of workstations. Retry deployment.",
                "severity": "medium",
                "domain": "security"
            }
        ],
        "networking": [
            {
                "title": "WAN link experiencing packet loss",
                "description": "Remote office WAN link showing 3% packet loss. Video conferencing affected.",
                "severity": "high",
                "domain": "networking"
            },
            {
                "title": "DHCP pool exhaustion",
                "description": "DHCP running out of addresses on floor 3. 95% pool utilization.",
                "severity": "high",
                "domain": "networking"
            },
            {
                "title": "DNS resolution timeout for external domains",
                "description": "Users reporting slow DNS lookups for external websites. TTL investigation needed.",
                "severity": "medium",
                "domain": "networking"
            },
            {
                "title": "Switch port errors on core network",
                "description": "Core switch port flapping detected. CRC errors increasing. Cable connectivity check needed.",
                "severity": "high",
                "domain": "networking"
            }
        ],
        "cloud": [
            {
                "title": "Auto-scaling threshold misconfigured",
                "description": "Kubernetes pods not scaling during load spike. CPU at 95% but no new replicas spawned.",
                "severity": "high",
                "domain": "cloud"
            },
            {
                "title": "AWS RDS backup snapshot failed",
                "description": "Automated RDS backup snapshot failed. Manual backup created but policy violation.",
                "severity": "high",
                "domain": "cloud"
            },
            {
                "title": "Container registry quota exceeded",
                "description": "Docker container repository at 98% quota. Need cleanup or expansion.",
                "severity": "medium",
                "domain": "cloud"
            },
            {
                "title": "Kubernetes cluster upgrade pending",
                "description": "K8s 1.28 to 1.29 upgrade recommended. Security patches required.",
                "severity": "medium",
                "domain": "cloud"
            }
        ],
        "storage": [
            {
                "title": "SAN array performance degradation",
                "description": "Storage array IOPS at 85% capacity. Latency spike to 500ms. Performance tuning needed.",
                "severity": "high",
                "domain": "storage"
            },
            {
                "title": "NAS quota enforcement failing",
                "description": "Users exceeding quotas but no rejection. Quota script not running.",
                "severity": "medium",
                "domain": "storage"
            },
            {
                "title": "Backup deduplication ratio declining",
                "description": "Dedup ratio dropped from 18:1 to 12:1. Retention policy review needed.",
                "severity": "medium",
                "domain": "storage"
            }
        ],
        "monitoring": [
            {
                "title": "Monitoring agent down on 15 servers",
                "description": "Monitoring agents unresponsive on 15 production servers. Visibility lost.",
                "severity": "critical",
                "domain": "monitoring"
            },
            {
                "title": "Alert storm from misconfigured threshold",
                "description": "Alerts firing every 30 seconds from threshold typo. 50K alerts in 1 hour.",
                "severity": "high",
                "domain": "monitoring"
            },
            {
                "title": "Dashboard datasource connection timeout",
                "description": "Grafana dashboards showing no data. Prometheus connection pooling issue.",
                "severity": "high",
                "domain": "monitoring"
            }
        ],
        "performance": [
            {
                "title": "Web application response time increased 300%",
                "description": "API response time degraded from 100ms to 400ms. Database query analysis shows N+1 pattern.",
                "severity": "critical",
                "domain": "performance"
            },
            {
                "title": "Report generation timeout after update",
                "description": "Monthly reports timing out at 5 minutes. Queries need optimization.",
                "severity": "high",
                "domain": "performance"
            },
            {
                "title": "Batch job completing 2 hours late",
                "description": "Nightly ETL job taking 6 hours instead of 4. Data warehouse impact.",
                "severity": "medium",
                "domain": "performance"
            }
        ],
        "backup": [
            {
                "title": "Backup window exceeding SLA",
                "description": "Full backup taking 8 hours. SLA requires completion within 6 hours.",
                "severity": "high",
                "domain": "backup"
            },
            {
                "title": "Restore test failed - data integrity issue",
                "description": "Backup restoration failed due to corrupted blocks. Need backup validation.",
                "severity": "high",
                "domain": "backup"
            },
            {
                "title": "Incremental backup not running",
                "description": "Incremental backups skipped for 3 days. Restore time window increasing.",
                "severity": "medium",
                "domain": "backup"
            }
        ]
    }
    
    @staticmethod
    def generate_tickets(count: int = 50) -> List[Dict]:
        """
        Generate realistic demo tickets
        
        Args:
            count: Number of tickets to generate
            
        Returns:
            List of ticket dictionaries
        """
        tickets = []
        now = datetime.now()
        
        for i in range(count):
            # Random domain
            domain = random.choice(list(SeedDataGenerator.TICKET_TEMPLATES.keys()))
            template = random.choice(SeedDataGenerator.TICKET_TEMPLATES[domain])
            
            # Random timestamps
            created_ago_hours = random.randint(1, 168)  # Last 7 days
            created_at = now - timedelta(hours=created_ago_hours)
            
            # Some tickets have first response, some don't
            has_response = random.random() < 0.7
            first_response_at = None
            if has_response:
                response_delay = random.randint(5, 120)  # 5 min to 2 hours
                first_response_at = created_at + timedelta(minutes=response_delay)
            
            # Some tickets are resolved
            is_resolved = random.random() < 0.5
            resolved_at = None
            if is_resolved:
                resolution_delay = random.randint(30, 720)  # 30 min to 12 hours
                resolved_at = created_at + timedelta(minutes=resolution_delay)
            
            ticket = {
                "id": f"TKT-{1000 + i}",
                "title": template["title"],
                "description": template["description"],
                "severity": template["severity"],
                "domain": template["domain"],
                "status": "resolved" if is_resolved else ("in_progress" if has_response else "open"),
                "created_at": created_at.isoformat() + "Z",
                "first_response_at": first_response_at.isoformat() + "Z" if first_response_at else None,
                "resolved_at": resolved_at.isoformat() + "Z" if resolved_at else None,
                "assigned_team": SeedDataGenerator._get_team_for_domain(domain),
                "priority": SeedDataGenerator._get_priority(template["severity"])
            }
            
            tickets.append(ticket)
        
        return tickets
    
    @staticmethod
    def _get_team_for_domain(domain: str) -> str:
        """Get team name for domain"""
        team_mapping = {
            "infrastructure": "Infrastructure Team",
            "database": "Database Team",
            "security": "Security Team",
            "networking": "Networking Team",
            "cloud": "Cloud Operations",
            "storage": "Storage Team",
            "backup": "Backup & Recovery Team",
            "monitoring": "Monitoring Team",
            "performance": "Performance Engineering"
        }
        return team_mapping.get(domain, "General IT Support")
    
    @staticmethod
    def _get_priority(severity: str) -> int:
        """Convert severity to priority number"""
        priority_map = {
            "critical": 1,
            "high": 2,
            "medium": 3,
            "low": 4
        }
        return priority_map.get(severity, 3)
    
    @staticmethod
    def save_to_json(tickets: List[Dict], filepath: str):
        """Save tickets to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(tickets, f, indent=2)
    
    @staticmethod
    def print_sample(tickets: List[Dict], count: int = 5):
        """Print sample tickets for review"""
        print(f"\n{'='*80}")
        print(f"Sample Generated Tickets (showing {min(count, len(tickets))})")
        print(f"{'='*80}\n")
        
        for ticket in tickets[:count]:
            print(f"ID: {ticket['id']}")
            print(f"Title: {ticket['title']}")
            print(f"Severity: {ticket['severity'].upper()}")
            print(f"Domain: {ticket['domain']}")
            print(f"Status: {ticket['status']}")
            print(f"Created: {ticket['created_at']}")
            print("-" * 80)


if __name__ == "__main__":
    # Generate demo data
    tickets = SeedDataGenerator.generate_tickets(50)
    
    # Display samples
    SeedDataGenerator.print_sample(tickets)
    
    # Save to file
    SeedDataGenerator.save_to_json(tickets, "demo_tickets.json")
    print(f"\n✓ Generated {len(tickets)} tickets and saved to demo_tickets.json")
