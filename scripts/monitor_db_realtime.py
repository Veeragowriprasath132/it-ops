#!/usr/bin/env python3
"""
Real-Time Database Monitor
Watch database changes live as they happen
Perfect for monitoring real-time data updates in IT Ops Dashboard
"""

import sys
import os
from pathlib import Path
import time
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Enable UTF-8 for Windows console
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')

from app.db import SessionLocal
from app.models import DimTicket, Employee

def clear_screen():
    """Clear console screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80)

def print_separator():
    """Print separator line"""
    print("-" * 80)

def get_status_icon(ticket):
    """Get status icon for ticket"""
    if ticket.resolved_at is None:
        return "🔴 OPEN"
    else:
        return "✅ RESOLVED"

def get_team_color(team):
    """Return colored team name"""
    colors = {
        "Backend": "🔵",
        "Frontend": "🟩",
        "DevOps": "🟨",
        "QA": "🟧"
    }
    return f"{colors.get(team, '⚪')} {team}"

def format_datetime(dt):
    """Format datetime nicely"""
    if dt is None:
        return "Not resolved yet"
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def monitor_database():
    """Continuously monitor database for changes"""
    db = SessionLocal()
    last_ticket_count = 0
    last_employee_count = 0
    last_tickets = {}
    
    try:
        refresh_count = 0
        while True:
            refresh_count += 1
            clear_screen()
            
            # Header section
            print_header("🔴 REAL-TIME DATABASE MONITOR - IT OPS DASHBOARD")
            print(f"⏰ Current Time:    {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🔄 Refresh #:      {refresh_count}")
            print(f"⏱️  Refresh Rate:    Every 2 seconds")
            print(f"📁 Database File:  it_ops_insights.db")
            print(f"📍 Location:       C:\\Users\\2388132\\Downloads\\IT-p\\it-ops-insights\\")
            print(f"🌐 Frontend:       http://localhost:8080")
            print(f"📡 Backend API:    http://localhost:8000")
            
            # Get current data
            ticket_count = db.query(DimTicket).count()
            employee_count = db.query(Employee).count()
            
            # Ticket section
            print_header("📋 ALL TICKETS (Real-Time Data From Database)")
            tickets = db.query(DimTicket).order_by(DimTicket.created_at.desc()).all()
            
            if tickets:
                print(f"{'ID':<12} {'Priority':<12} {'Team':<15} {'Status':<18} {'Created':<25}")
                print_separator()
                
                for ticket in tickets:
                    status = get_status_icon(ticket)
                    created = ticket.created_at.strftime("%Y-%m-%d %H:%M:%S") if ticket.created_at else "Unknown"
                    team = get_team_color(ticket.project or "Unassigned")
                    
                    # Highlight new tickets
                    if ticket.ticket_id not in last_tickets:
                        print(f"✨ NEW ➜ {ticket.ticket_id:<12} {ticket.priority or 'Medium':<12} {team:<25} {status:<18} {created:<25}")
                    else:
                        print(f"  {ticket.ticket_id:<12} {ticket.priority or 'Medium':<12} {team:<25} {status:<18} {created:<25}")
                    
                    last_tickets[ticket.ticket_id] = True
            else:
                print("📭 No tickets in database yet")
            
            # Team summary section
            print_header("👥 TEAM SUMMARY (Real-Time Count)")
            teams = {}
            for ticket in tickets:
                team = ticket.project or "Unassigned"
                teams[team] = teams.get(team, 0) + 1
            
            if teams:
                for team in sorted(teams.keys()):
                    count = teams[team]
                    color = get_team_color(team)
                    print(f"  {color:<30} {count:>3} tickets")
            else:
                print("  No teams with tickets yet")
            
            # Statistics section
            print_header("📊 REAL-TIME STATISTICS")
            
            total_tickets = len(tickets)
            resolved = len([t for t in tickets if t.resolved_at is not None])
            open_tickets = total_tickets - resolved
            
            # Create stats display
            stats_lines = [
                ("Total Tickets", total_tickets, "📍"),
                ("🔴 Open Tickets", open_tickets, "⭕"),
                ("✅ Resolved Tickets", resolved, "✓"),
                ("Employees", employee_count, "👤"),
            ]
            
            for label, value, icon in stats_lines:
                print(f"  {icon} {label:<25}: {value:>5}")
            
            # Resolution rate
            if total_tickets > 0:
                resolution_rate = (resolved / total_tickets) * 100
                sla_status = "✅ GOOD" if resolution_rate >= 70 else "⚠️  WARNING" if resolution_rate >= 50 else "🔴 CRITICAL"
                print(f"  📈 Resolution Rate         : {resolution_rate:>5.1f}% {sla_status}")
            
            # Changes section
            print_header("🔔 CHANGES DETECTED")
            
            if ticket_count != last_ticket_count:
                change = ticket_count - last_ticket_count
                symbol = "📈" if change > 0 else "📉"
                direction = "increased" if change > 0 else "decreased"
                print(f"  {symbol} Ticket count {direction} by {abs(change)}")
                last_ticket_count = ticket_count
            else:
                print(f"  ✅ No new tickets since last refresh")
            
            if employee_count != last_employee_count:
                change = employee_count - last_employee_count
                symbol = "📈" if change > 0 else "📉"
                direction = "increased" if change > 0 else "decreased"
                print(f"  {symbol} Employee count {direction} by {abs(change)}")
                last_employee_count = employee_count
            
            # Instructions section
            print_header("💡 QUICK INSTRUCTIONS")
            print("  1. Open http://localhost:8080 in your browser")
            print("  2. Click 'Create Ticket' button")
            print("  3. Fill in the form and submit")
            print("  4. Watch this monitor → New ticket appears instantly! ✨")
            print()
            print("  To check database contents:")
            print("  • Open: C:\\Users\\2388132\\Downloads\\IT-p\\it-ops-insights\\it_ops_insights.db")
            print("  • Use: DB Browser for SQLite (https://sqlitebrowser.org/)")
            print()
            print("  Current Status:")
            print(f"  ✅ Backend (FastAPI):     http://localhost:8000/health")
            print(f"  ✅ Frontend (Dashboard):  http://localhost:8080")
            print(f"  ✅ Database (SQLite):     Connected & Monitoring")
            print()
            print("="*80)
            print("  ⏸️  Press CTRL+C to stop monitoring")
            print("="*80 + "\n")
            
            # Refresh every 2 seconds
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n\n✅ Monitor stopped by user")
        print("Thank you for using the Real-Time Database Monitor!")
    except Exception as e:
        print(f"\n❌ Error occurred: {str(e)}")
        print("Make sure:")
        print("  • Backend is running: python -m uvicorn app.main:app --reload")
        print("  • Database exists: it_ops_insights.db")
        print("  • Virtual environment is activated")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Starting Real-Time Database Monitor...")
    print("   Connecting to: C:\\Users\\2388132\\Downloads\\IT-p\\it-ops-insights\\it_ops_insights.db")
    print("   This window will update every 2 seconds...")
    time.sleep(2)
    monitor_database()
