#!/usr/bin/env python
"""
Performance Monitor - Track Dashboard and API Performance
Monitors response times, database queries, and system resources
"""

import sys
import time
from pathlib import Path
from datetime import datetime
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

class PerformanceMonitor:
    """Monitor system and API performance"""
    
    def __init__(self):
        self.metrics = {}
        self.start_time = None
    
    def start(self):
        """Start monitoring"""
        self.start_time = datetime.now()
        print("\n" + "="*70)
        print("⚡ Performance Monitor - IT Ops Dashboard")
        print("="*70)
        print(f"Started: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    def test_database_performance(self):
        """Test database query performance"""
        print("\n📊 Database Performance Test")
        print("-" * 70)
        
        try:
            from app.db import SessionLocal
            from app.models import DimEmployee, DimTicket
            
            db = SessionLocal()
            
            tests = {
                "Fetch all employees": lambda: db.query(DimEmployee).all(),
                "Count employees": lambda: db.query(DimEmployee).count(),
                "Fetch all tickets": lambda: db.query(DimTicket).all(),
                "Count tickets": lambda: db.query(DimTicket).count(),
                "Filter tickets by status": lambda: db.query(DimTicket).filter(
                    DimTicket.Status == "Open"
                ).all(),
                "Join employees & tickets": lambda: db.query(DimEmployee).join(
                    DimTicket
                ).count(),
            }
            
            for test_name, query_func in tests.items():
                try:
                    start = time.time()
                    result = query_func()
                    elapsed = (time.time() - start) * 1000  # Convert to ms
                    
                    if isinstance(result, list):
                        count = len(result)
                        print(f"✓ {test_name:<35} {elapsed:6.2f}ms ({count} rows)")
                    else:
                        count = result
                        print(f"✓ {test_name:<35} {elapsed:6.2f}ms (count: {count})")
                    
                    self.metrics[test_name] = elapsed
                except Exception as e:
                    print(f"✗ {test_name:<35} Failed: {str(e)[:40]}")
            
            db.close()
        
        except Exception as e:
            print(f"✗ Database test failed: {e}")
    
    def test_api_endpoints(self):
        """Test API endpoint response times"""
        print("\n🌐 API Endpoint Performance Test")
        print("-" * 70)
        
        try:
            import requests
            
            endpoints = {
                "GET /api/dashboard/teams": "http://localhost:8000/api/dashboard/teams",
                "GET /api/dashboard/tickets": "http://localhost:8000/api/dashboard/tickets",
                "GET /api/dashboard/kpis": "http://localhost:8000/api/dashboard/kpis",
                "GET /api/dashboard/team-members/Backend": "http://localhost:8000/api/dashboard/team-members/Backend",
                "GET /api/dashboard/team-performance": "http://localhost:8000/api/dashboard/team-performance",
            }
            
            for endpoint_name, url in endpoints.items():
                try:
                    start = time.time()
                    response = requests.get(url, timeout=10)
                    elapsed = (time.time() - start) * 1000  # Convert to ms
                    
                    if response.status_code == 200:
                        try:
                            data = response.json()
                            size = len(json.dumps(data)) / 1024  # Convert to KB
                            print(f"✓ {endpoint_name:<35} {elapsed:6.2f}ms ({size:.1f}KB)")
                        except:
                            print(f"✓ {endpoint_name:<35} {elapsed:6.2f}ms (response OK)")
                        
                        self.metrics[endpoint_name] = elapsed
                    else:
                        print(f"⚠️  {endpoint_name:<35} Status: {response.status_code}")
                
                except requests.exceptions.ConnectionError:
                    print(f"✗ {endpoint_name:<35} Connection refused (API not running)")
                except Exception as e:
                    print(f"✗ {endpoint_name:<35} Error: {str(e)[:40]}")
        
        except ImportError:
            print("⚠️  requests library not installed. Skipping API tests.")
    
    def test_frontend_load(self):
        """Test frontend loading"""
        print("\n🖥️  Frontend Load Test")
        print("-" * 70)
        
        try:
            import requests
            
            url = "http://localhost:8080/"
            
            try:
                start = time.time()
                response = requests.get(url, timeout=10)
                elapsed = (time.time() - start) * 1000
                
                if response.status_code == 200:
                    size = len(response.content) / 1024
                    print(f"✓ Frontend HTTP GET        {elapsed:6.2f}ms ({size:.1f}KB)")
                    self.metrics["Frontend Load"] = elapsed
                else:
                    print(f"⚠️  Frontend returned status: {response.status_code}")
            
            except requests.exceptions.ConnectionError:
                print(f"✗ Frontend not accessible (server not running on port 8080)")
            except Exception as e:
                print(f"✗ Frontend test failed: {e}")
        
        except ImportError:
            print("⚠️  requests library not installed. Skipping frontend test.")
    
    def test_system_resources(self):
        """Test system resource usage"""
        print("\n💻 System Resources")
        print("-" * 70)
        
        try:
            import psutil
            import os
            
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            print(f"✓ CPU Usage           {cpu_percent:.1f}%")
            
            # Memory
            memory = psutil.virtual_memory()
            print(f"✓ Memory Used         {memory.percent:.1f}% ({memory.used / 1024**3:.1f}GB / {memory.total / 1024**3:.1f}GB)")
            
            # Disk
            disk = psutil.disk_usage('/')
            print(f"✓ Disk Used           {disk.percent:.1f}% ({disk.used / 1024**3:.1f}GB / {disk.total / 1024**3:.1f}GB)")
            
            # Process
            process = psutil.Process(os.getpid())
            print(f"✓ Process Memory      {process.memory_info().rss / 1024**2:.1f}MB")
        
        except ImportError:
            print("ℹ️  psutil not installed. Install with: pip install psutil")
        except Exception as e:
            print(f"⚠️  System resource test: {e}")
    
    def generate_report(self):
        """Generate performance report"""
        print("\n" + "="*70)
        print("📈 Performance Report")
        print("="*70)
        
        if not self.metrics:
            print("No metrics collected")
            return
        
        # Sort by response time
        sorted_metrics = sorted(self.metrics.items(), key=lambda x: x[1], reverse=True)
        
        print("\nSlowest Operations:")
        print("-" * 70)
        for i, (name, elapsed) in enumerate(sorted_metrics[:5], 1):
            print(f"{i}. {name:<40} {elapsed:6.2f}ms")
        
        print("\nFastest Operations:")
        print("-" * 70)
        for i, (name, elapsed) in enumerate(reversed(sorted_metrics[-5:]), 1):
            print(f"{i}. {name:<40} {elapsed:6.2f}ms")
        
        # Average
        avg_time = sum(self.metrics.values()) / len(self.metrics)
        print("\n" + "-" * 70)
        print(f"Average Response Time: {avg_time:.2f}ms")
        print(f"Total Operations: {len(self.metrics)}")
        
        # Performance rating
        print("\n" + "="*70)
        print("⭐ Performance Rating")
        print("="*70)
        
        if avg_time < 100:
            rating = "🟢 Excellent"
        elif avg_time < 300:
            rating = "🟡 Good"
        elif avg_time < 1000:
            rating = "🟠 Fair"
        else:
            rating = "🔴 Slow"
        
        print(f"{rating} (Avg: {avg_time:.2f}ms)")
        
        # Recommendations
        print("\n" + "="*70)
        print("💡 Recommendations")
        print("="*70)
        
        slow_ops = [m for m in self.metrics.values() if m > 500]
        if slow_ops:
            print("⚠️  Found slow operations (>500ms). Consider:")
            print("   - Adding database indexes")
            print("   - Implementing caching")
            print("   - Optimizing queries")
        else:
            print("✓ No slow operations detected")
        
        if "Database Performance Test" in self.metrics:
            if self.metrics["Database Performance Test"] > 1000:
                print("⚠️  Database queries slow. Check:")
                print("   - Database indexes")
                print("   - Query optimization")
            else:
                print("✓ Database queries are performant")
    
    def end(self):
        """End monitoring"""
        elapsed = datetime.now() - self.start_time
        print("\n" + "="*70)
        print(f"Monitor Duration: {elapsed}")
        print("="*70 + "\n")


def main():
    """Run performance monitor"""
    monitor = PerformanceMonitor()
    monitor.start()
    
    # Run all tests
    monitor.test_database_performance()
    monitor.test_api_endpoints()
    monitor.test_frontend_load()
    monitor.test_system_resources()
    
    # Generate report
    monitor.generate_report()
    monitor.end()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⛔ Monitor interrupted by user")
    except Exception as e:
        print(f"\n❌ Monitor error: {e}")
        import traceback
        traceback.print_exc()
