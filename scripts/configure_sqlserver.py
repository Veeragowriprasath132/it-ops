#!/usr/bin/env python
"""
SQL Server Configuration Assistant
Helps configure and test SQL Server connection
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

def print_header(title):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def check_odbc_driver():
    """Check if ODBC Driver 17 is installed"""
    print("\n🔍 Checking ODBC Driver Installation...")
    
    try:
        import pyodbc
        drivers = pyodbc.drivers()
        
        odbc_17 = any('17' in d or 'ODBC Driver 17' in d for d in drivers)
        
        if odbc_17:
            print("✓ ODBC Driver 17 found:")
            for driver in drivers:
                if '17' in driver or 'ODBC' in driver:
                    print(f"  - {driver}")
            return True
        else:
            print("✗ ODBC Driver 17 not found")
            print("\n📥 To install ODBC Driver 17:")
            print("  1. Download from:")
            print("     https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server")
            print("  2. Or use Windows Package Manager:")
            print("     winget install Microsoft.ODBCDriver17forSQLServer")
            return False
    
    except Exception as e:
        print(f"✗ Error checking drivers: {e}")
        return False

def check_sql_server_service():
    """Check if SQL Server service is running"""
    print("\n🔍 Checking SQL Server Service Status...")
    
    try:
        import subprocess
        
        services_to_check = [
            ("MSSQLSERVER", "SQL Server (Default Instance)"),
            ("MSSQL$SQLEXPRESS", "SQL Server Express"),
        ]
        
        found_any = False
        
        for service_name, display_name in services_to_check:
            try:
                result = subprocess.run(
                    ["powershell", "-Command", f"Get-Service -Name '{service_name}' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Status"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode == 0 and result.stdout.strip():
                    status = result.stdout.strip()
                    if status.lower() == "running":
                        print(f"✓ {display_name}: {status}")
                        found_any = True
                    else:
                        print(f"⚠️  {display_name}: {status} (not running)")
            except:
                pass
        
        if not found_any:
            print("⚠️  No SQL Server services found running")
            print("\n📋 To start SQL Server:")
            print("  1. Open Services.msc")
            print("  2. Find 'SQL Server (MSSQLSERVER)' or 'SQL Server (SQLEXPRESS)'")
            print("  3. Right-click → Start")
            return False
        
        return True
    
    except Exception as e:
        print(f"✗ Error checking service: {e}")
        return False

def test_connection_strings():
    """Test various connection strings"""
    print("\n🔍 Testing Connection Strings...")
    
    import pyodbc
    
    connection_attempts = [
        ("localhost", "localhost"),
        ("127.0.0.1", "127.0.0.1"),
        ("(local)", "(local)"),
        (".", "."),
    ]
    
    password = "YourPassword123!"
    
    found_working = None
    
    for server_name, display_name in connection_attempts:
        try:
            conn_str = f"Driver={{ODBC Driver 17 for SQL Server}};Server={server_name};UID=SA;PWD={password};"
            
            print(f"\n  Testing: {display_name}...", end=" ")
            
            conn = pyodbc.connect(conn_str, timeout=3)
            cursor = conn.cursor()
            cursor.execute("SELECT @@VERSION")
            version = cursor.fetchone()
            
            print(f"✓ Connected!")
            print(f"    Version: {str(version[0])[:80]}...")
            
            conn.close()
            
            if not found_working:
                found_working = display_name
        
        except pyodbc.Error as e:
            error_msg = str(e)
            if "Login failed" in error_msg:
                print(f"✗ Login failed (wrong password?)")
            elif "Server does not exist" in error_msg or "Named Pipes" in error_msg:
                print(f"✗ Server not found")
            else:
                print(f"✗ {error_msg[:50]}")
        
        except Exception as e:
            print(f"✗ {str(e)[:50]}")
    
    return found_working

def generate_connection_string(server_name):
    """Generate connection string for .env"""
    print("\n📝 Generated Connection String:")
    print("="*70)
    
    password = "YourPassword123!"
    
    conn_str = f"mssql+pyodbc://SA:{password}@{server_name}:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server"
    
    print("\n.env Configuration:")
    print("-"*70)
    print(f"DATABASE_URL={conn_str}")
    print("-"*70)
    
    print("\n📋 Steps to apply:")
    print("1. Open .env file")
    print("2. Replace or add the DATABASE_URL line above")
    print("3. Save the file")
    print("4. Run: python scripts/init_db.py")
    
    return conn_str

def check_database_exists(server_name):
    """Check if IT_Ops_Performance database exists"""
    print("\n🔍 Checking Database Existence...")
    
    try:
        import pyodbc
        
        password = "YourPassword123!"
        conn_str = f"Driver={{ODBC Driver 17 for SQL Server}};Server={server_name};UID=SA;PWD={password};"
        
        conn = pyodbc.connect(conn_str, timeout=3)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sys.databases WHERE name='IT_Ops_Performance'")
        result = cursor.fetchone()
        
        if result:
            print("✓ Database 'IT_Ops_Performance' exists")
            
            # Check tables
            cursor.execute("""
                SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_CATALOG='IT_Ops_Performance'
            """)
            table_count = cursor.fetchone()[0]
            print(f"  Tables: {table_count}")
        else:
            print("⚠️  Database 'IT_Ops_Performance' does not exist")
            print("    Run: python scripts/init_db.py")
        
        conn.close()
    
    except Exception as e:
        print(f"✗ Error checking database: {str(e)[:60]}")

def main():
    """Run configuration assistant"""
    print_header("SQL Server Configuration Assistant")
    
    print("\n📋 This tool will help you configure SQL Server for the IT Ops Dashboard")
    
    # Step 1: Check ODBC
    if not check_odbc_driver():
        print("\n⚠️  ODBC Driver 17 is required. Please install it first.")
        return
    
    # Step 2: Check SQL Server Service
    if not check_sql_server_service():
        print("\n⚠️  SQL Server service not found. Please start it first.")
        return
    
    # Step 3: Test Connections
    working_server = test_connection_strings()
    
    if not working_server:
        print("\n✗ Could not connect to any SQL Server instance")
        print("\n💡 Troubleshooting:")
        print("  1. Verify SA password is 'YourPassword123!'")
        print("  2. Verify SQL Server service is running")
        print("  3. Verify ODBC Driver 17 is installed")
        print("  4. Try different server names: localhost, 127.0.0.1, (local), .")
        return
    
    # Step 4: Generate connection string
    conn_str = generate_connection_string(working_server)
    
    # Step 5: Check database
    check_database_exists(working_server)
    
    print_header("Next Steps")
    print("""
1. ✓ SQL Server is accessible
2. ✓ ODBC Driver 17 is installed
3. ✓ Connection string is ready

Now follow these steps:

A. Update .env file:
   - Replace DATABASE_URL with the generated connection string above
   - Save the file

B. Initialize database:
   python scripts/init_db.py

C. Start application:
   Terminal 1: python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   Terminal 2: cd web; python -m http.server 8080

D. Access dashboard:
   http://localhost:8080

E. Verify data:
   python scripts/test_connections.py
    """)
    
    print_header("SQL Server Management Studio (SSMS)")
    print("""
For advanced database management:

1. Download SSMS:
   https://learn.microsoft.com/en-us/sql/ssms/download-sql-server-management-studio-ssms

2. Connect using:
   Server: """ + working_server + """
   Authentication: SQL Server Authentication
   Login: SA
   Password: YourPassword123!

3. View data:
   - Databases → IT_Ops_Performance
   - Tables: dim_employee, dim_ticket
    """)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⛔ Configuration interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
