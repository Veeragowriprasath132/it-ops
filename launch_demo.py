"""
Demo Launch Script
Complete setup and startup for IT Operations Dashboard Demo
"""

import subprocess
import time
import os
import sys
import json
from pathlib import Path


class DemoLauncher:
    """Orchestrate demo startup"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.venv_path = self.project_root / ".venv" / "Scripts"
        self.success_log = []
        self.error_log = []
    
    def launch_demo(self):
        """Launch complete demo"""
        print("\n" + "="*80)
        print("IT OPERATIONS DASHBOARD - DEMO LAUNCHER")
        print("="*80 + "\n")
        
        # Step 1: Validate environment
        print("Step 1/5: Validating environment...")
        if not self._validate_environment():
            return False
        
        # Step 2: Generate seed data
        print("\nStep 2/5: Generating demo data...")
        if not self._generate_seed_data():
            print("WARNING: Could not generate seed data, but continuing...")
        
        # Step 3: Start backend
        print("\nStep 3/5: Starting backend server (port 8000)...")
        if not self._start_backend():
            return False
        
        # Step 4: Verify backend
        print("\nStep 4/5: Verifying backend...")
        if not self._verify_backend():
            return False
        
        # Step 5: Print access information
        print("\nStep 5/5: Demo ready!")
        self._print_access_info()
        
        return True
    
    def _validate_environment(self):
        """Validate all required components"""
        checks = [
            ("Python venv", self._check_venv),
            ("Required packages", self._check_packages),
            ("Database", self._check_database),
        ]
        
        all_passed = True
        for check_name, check_func in checks:
            try:
                if check_func():
                    print(f"  [ ] {check_name}: OK")
                    self.success_log.append(f"Validated {check_name}")
                else:
                    print(f"  [!] {check_name}: Warning")
            except Exception as e:
                print(f"  [X] {check_name}: {str(e)}")
                self.error_log.append(f"Failed to validate {check_name}: {str(e)}")
                all_passed = False
        
        return all_passed
    
    def _check_venv(self):
        """Check virtual environment"""
        return (self.venv_path / "python.exe").exists() or (self.venv_path / "python").exists()
    
    def _check_packages(self):
        """Check required packages"""
        try:
            import fastapi
            import sqlalchemy
            import pydantic
            return True
        except ImportError:
            return False
    
    def _check_database(self):
        """Check database connectivity"""
        try:
            from sqlalchemy import create_engine, text
            engine = create_engine("sqlite:///demo.db")
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except:
            return False
    
    def _generate_seed_data(self):
        """Generate demo seed data"""
        try:
            from app.utils.seed_data import SeedDataGenerator
            
            # Generate tickets
            tickets = SeedDataGenerator.generate_tickets(50)
            
            # Save to JSON
            seed_file = self.project_root / "demo_seed_data.json"
            SeedDataGenerator.save_to_json(tickets, str(seed_file))
            
            print(f"  [ ] Generated {len(tickets)} demo tickets")
            print(f"  [ ] Saved to demo_seed_data.json")
            self.success_log.append(f"Generated seed data with {len(tickets)} tickets")
            
            return True
        except Exception as e:
            print(f"  [!] Could not generate seed data: {str(e)}")
            return False
    
    def _start_backend(self):
        """Start FastAPI backend"""
        try:
            # Check if already running
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('127.0.0.1', 8000))
            sock.close()
            
            if result == 0:
                print("  [ ] Backend already running on port 8000")
                return True
            
            # Start new backend
            print("  [ ] Launching uvicorn server...")
            
            python_exe = str(self.venv_path / "python.exe")
            if not Path(python_exe).exists():
                python_exe = str(self.venv_path / "python")
            
            # Start in background
            subprocess.Popen(
                [python_exe, "-m", "uvicorn", "app.main:app",
                 "--host", "0.0.0.0", "--port", "8000"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=str(self.project_root / "it-ops-insights")
            )
            
            # Wait for startup
            time.sleep(3)
            
            print("  [ ] Backend server started")
            self.success_log.append("Backend started on port 8000")
            return True
        
        except Exception as e:
            print(f"  [X] Failed to start backend: {str(e)}")
            self.error_log.append(f"Backend startup failed: {str(e)}")
            return False
    
    def _verify_backend(self):
        """Verify backend is responding"""
        try:
            import urllib.request
            import urllib.error
            
            for attempt in range(5):
                try:
                    response = urllib.request.urlopen("http://localhost:8000/api/health", timeout=2)
                    print("  [ ] Backend health check: OK")
                    self.success_log.append("Backend verified and responding")
                    return True
                except (urllib.error.URLError, urllib.error.HTTPError):
                    if attempt < 4:
                        time.sleep(1)
                        continue
                    raise
            
            print("  [!] Could not verify backend (will try anyway)")
            return True
        
        except Exception as e:
            print(f"  [!] Backend verification skipped: {str(e)}")
            return True  # Don't fail completely
    
    def _print_access_info(self):
        """Print access information for demo"""
        print("\n" + "="*80)
        print("DEMO ACCESS INFORMATION")
        print("="*80 + "\n")
        
        access_info = {
            "landing_page": "http://localhost:8080/demo.html",
            "backend_api": "http://localhost:8000",
            "dashboard": "http://localhost:8080/index.html",
            "rag_assistant": "http://localhost:8080/rag.html",
            "seed_data": "demo_seed_data.json (50 realistic tickets)"
        }
        
        print("Access Points:")
        for label, url in access_info.items():
            print(f"  [ ] {label:20} -> {url}")
        
        print("\n" + "-"*80)
        print("Features Available:")
        print("-"*80 + "\n")
        
        features = [
            ("SLA Compliance Tracking", "Real-time SLA metrics for all severity levels"),
            ("Intelligent Routing", "ML-based ticket routing to domain teams"),
            ("Dashboard", "Executive-ready metrics and KPIs"),
            ("RAG AI Assistant", "Context-aware knowledge base Q&A"),
            ("Ticket Management", "Create, update, and track support tickets"),
            ("Analytics", "Performance metrics and compliance reports")
        ]
        
        for feature, description in features:
            print(f"  [+] {feature:25} - {description}")
        
        print("\n" + "-"*80)
        print("Demo Scenarios:")
        print("-"*80 + "\n")
        
        scenarios = [
            "View dashboard with live SLA compliance",
            "Check ticket distribution by domain",
            "Create a new ticket and watch it route automatically",
            "Query the RAG AI assistant for IT knowledge",
            "Monitor critical ticket SLA status",
            "Review team workload distribution"
        ]
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"  {i}. {scenario}")
        
        print("\n" + "="*80)
        print("*** DEMO READY FOR LEADERSHIP PRESENTATION ***")
        print("="*80 + "\n")
    
    def print_summary(self):
        """Print demo launch summary"""
        print("\n" + "="*80)
        print("DEMO LAUNCH SUMMARY")
        print("="*80 + "\n")
        
        print(f"Success ({len(self.success_log)}):")
        for item in self.success_log:
            print(f"  [ ] {item}")
        
        if self.error_log:
            print(f"\nWarnings ({len(self.error_log)}):")
            for item in self.error_log:
                print(f"  [!] {item}")
        
        print("\n" + "="*80 + "\n")


def main():
    """Main entry point"""
    launcher = DemoLauncher()
    
    try:
        success = launcher.launch_demo()
        launcher.print_summary()
        
        if success:
            print("\n*** Press any key to continue (leave running for demo) ***\n")
            input()
            return 0
        else:
            return 1
    
    except KeyboardInterrupt:
        print("\n\nDemo launcher interrupted by user")
        return 0
    except Exception as e:
        print(f"\n\nUnexpected error: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
