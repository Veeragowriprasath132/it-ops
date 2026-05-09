#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Database Connection Tester
Test connectivity to various database systems
"""

import sys
import os
from pathlib import Path

# Fix encoding for Windows console
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_sqlite():
    """Test SQLite connection"""
    print("\n🔵 Testing SQLite Connection...")
    try:
        from app.db import engine
        from sqlalchemy import text
        
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("✓ SQLite connection successful!")
            return True
    except Exception as e:
        print(f"✗ SQLite connection failed: {e}")
        return False

def test_sqlserver():
    """Test SQL Server connection"""
    print("\n🟦 Testing SQL Server Connection...")
    try:
        import pyodbc
        
        connection_string = (
            'Driver={ODBC Driver 17 for SQL Server};'
            'Server=localhost;'
            'UID=SA;'
            'PWD=YourPassword123!;'
        )
        
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        cursor.execute("SELECT @@version")
        version = cursor.fetchone()
        print(f"✓ SQL Server connected! Version: {version[0][:50]}...")
        conn.close()
        return True
    except Exception as e:
        print(f"✗ SQL Server connection failed: {e}")
        print("  💡 Tip: Install pyodbc: pip install pyodbc")
        return False

def test_postgresql():
    """Test PostgreSQL connection"""
    print("\n🐘 Testing PostgreSQL Connection...")
    try:
        import psycopg2
        
        conn = psycopg2.connect(
            host="localhost",
            database="postgres",
            user="postgres",
            password="password"
        )
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✓ PostgreSQL connected! Version: {version[0][:50]}...")
        conn.close()
        return True
    except Exception as e:
        print(f"✗ PostgreSQL connection failed: {e}")
        print("  💡 Tip: Install psycopg2: pip install psycopg2-binary")
        return False

def test_mysql():
    """Test MySQL connection"""
    print("\n🐬 Testing MySQL Connection...")
    try:
        import mysql.connector
        
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="password",
            database="mysql"
        )
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✓ MySQL connected! Version: {version[0]}...")
        conn.close()
        return True
    except Exception as e:
        print(f"✗ MySQL connection failed: {e}")
        print("  💡 Tip: Install mysql-connector: pip install mysql-connector-python")
        return False

def test_app_database():
    """Test application database configuration"""
    print("\n🎯 Testing Application Database...")
    try:
        from app.db import engine, SessionLocal
        from app.models import DimEmployee, DimTicket
        
        # Test connection
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        
        # Test session
        db = SessionLocal()
        
        employees_count = db.query(DimEmployee).count()
        tickets_count = db.query(DimTicket).count()
        
        print("✓ Application database connected!")
        print(f"  📊 Employees: {employees_count}")
        print(f"  🎫 Tickets: {tickets_count}")
        
        db.close()
        return True
    except Exception as e:
        print(f"✗ Application database connection failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    print("\n🌐 Testing API Endpoints...")
    try:
        import requests
        
        endpoints = [
            "/api/dashboard/teams",
            "/api/dashboard/tickets",
            "/api/dashboard/kpis",
        ]
        
        all_ok = True
        for endpoint in endpoints:
            try:
                response = requests.get(f"http://localhost:8000{endpoint}", timeout=5)
                if response.status_code == 200:
                    print(f"✓ {endpoint} → 200 OK")
                else:
                    print(f"⚠️  {endpoint} → {response.status_code}")
                    all_ok = False
            except Exception as e:
                print(f"✗ {endpoint} → Connection failed")
                all_ok = False
        
        return all_ok
    except Exception as e:
        print(f"✗ API test failed: {e}")
        print("  💡 Make sure the FastAPI server is running on port 8000")
        return False

def print_system_info():
    """Print system information"""
    print("\n" + "="*60)
    print("📋 System Information")
    print("="*60)
    
    import platform
    import os
    from pathlib import Path
    
    print(f"OS: {platform.system()} {platform.release()}")
    print(f"Python: {platform.python_version()}")
    print(f"Project Path: {Path(__file__).parent.parent}")
    
    # Check if virtual environment is active
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✓ Virtual Environment: Active")
    else:
        print("⚠️  Virtual Environment: Not active")
    
    print("="*60)

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🔧 Database Connection Tester")
    print("="*60)
    
    print_system_info()
    
    results = {}
    
    # Test SQLite (always available)
    results["SQLite"] = test_sqlite()
    
    # Test other databases
    results["SQL Server"] = test_sqlserver()
    results["PostgreSQL"] = test_postgresql()
    results["MySQL"] = test_mysql()
    
    # Test application
    results["App Database"] = test_app_database()
    
    # Test API
    results["API Endpoints"] = test_api_endpoints()
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓" if result else "✗"
        print(f"{status} {test_name}")
    
    print("-"*60)
    print(f"Results: {passed}/{total} passed")
    print("="*60)
    
    if passed == total:
        print("🎉 All tests passed! Your database is ready to use.")
    else:
        print(f"⚠️  {total - passed} test(s) failed. Check the output above.")
    
    return passed == total

if __name__ == "__main__":
    from sqlalchemy import text
    
    success = main()
    sys.exit(0 if success else 1)
