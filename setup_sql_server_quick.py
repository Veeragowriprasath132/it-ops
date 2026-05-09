#!/usr/bin/env python
"""
Quick SQL Server Setup Script
One-command setup for SQL Server integration
"""

import os
import sys
from pathlib import Path

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_step(num, text):
    print(f"\n[{num}] {text}")

def main():
    root_dir = Path(__file__).parent.parent
    env_file = root_dir / '.env'
    
    print_header("SQL SERVER SETUP WIZARD")
    
    # Step 1: Check current database
    print_step(1, "Current Configuration")
    if env_file.exists():
        with open(env_file) as f:
            content = f.read()
            if 'sqlite' in content.lower():
                print("  Current: SQLite")
            elif 'mssql' in content.lower():
                print("  Current: SQL Server")
            else:
                print("  Current: Unknown")
    
    # Step 2: Ask for SQL Server setup option
    print_step(2, "SQL Server Setup Options")
    print("\n  [1] SQL Server Local Installation (Manual)")
    print("  [2] Docker SQL Server (Automated)")
    print("  [3] Already have SQL Server running")
    
    choice = input("\n  Select option (1-3): ").strip()
    
    if choice == '1':
        print_instructions_local()
    elif choice == '2':
        print_instructions_docker()
    elif choice == '3':
        update_env_for_sqlserver(env_file)
    else:
        print("  Invalid choice. Exiting.")
        return 1
    
    print("\n" + "="*70)
    return 0

def print_instructions_local():
    """Print local SQL Server installation instructions"""
    print_header("LOCAL SQL SERVER INSTALLATION")
    
    print("\nStep 1: Download & Install")
    print("  → Visit: https://www.microsoft.com/en-us/sql-server/sql-server-downloads")
    print("  → Download: SQL Server 2022 Express Edition")
    print("  → Run installer: SQLEXPR_x64_ENU.exe")
    
    print("\nStep 2: Installation Settings")
    print("  ✓ Feature Selection: Enable 'Database Engine Services'")
    print("  ✓ Instance Name: SQLEXPRESS (or your custom name)")
    print("  ✓ Authentication: Mixed Mode (SQL Server + Windows)")
    print("  ✓ SA Password: Set a strong password")
    
    print("\nStep 3: Download SQL Server Management Studio (SSMS)")
    print("  → Visit: https://aka.ms/ssmsfullsetup")
    print("  → Use for visual database management")
    
    print("\nStep 4: Start SQL Server Service")
    print("  PowerShell: Start-Service 'MSSQL$SQLEXPRESS'")
    
    print("\nStep 5: Create Database (in SSMS)")
    print("  SQL: CREATE DATABASE IT_Ops_Performance;")
    
    print("\nStep 6: Update Configuration")
    input("  Press Enter after SQL Server is running...")
    
    host = input("\n  Enter SQL Server host (default: localhost): ").strip() or "localhost"
    port = input("  Enter SQL Server port (default: 1433): ").strip() or "1433"
    instance = input("  Enter instance name (default: SQLEXPRESS): ").strip() or "SQLEXPRESS"
    user = input("  Enter username (default: SA): ").strip() or "SA"
    password = input("  Enter password: ").strip()
    
    if not password:
        print("  ✗ Password cannot be empty!")
        return
    
    connection_string = f"mssql+pyodbc://{user}:{password}@{host}:{port}/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server"
    
    env_file = Path.cwd() / '.env'
    update_env(env_file, connection_string)
    
    print("\n✓ Configuration updated!")
    print_next_steps()

def print_instructions_docker():
    """Print Docker SQL Server setup instructions"""
    print_header("DOCKER SQL SERVER SETUP")
    
    print("\nStep 1: Install Docker Desktop")
    print("  → Download: https://www.docker.com/products/docker-desktop")
    
    print("\nStep 2: Pull SQL Server Image")
    print("  PowerShell:")
    print("  docker pull mcr.microsoft.com/mssql/server:2022-latest")
    
    print("\nStep 3: Run SQL Server Container")
    print("  PowerShell:")
    print("  docker run -e \"ACCEPT_EULA=Y\" -e \"SA_PASSWORD=SetPassword123!\" \\")
    print("      -p 1433:1433 \\")
    print("      --name sql-server-2022 \\")
    print("      -d mcr.microsoft.com/mssql/server:2022-latest")
    
    print("\nStep 4: Verify Container")
    print("  docker ps | grep sql-server-2022")
    print("  (Wait 30-60 seconds for SQL Server to start)")
    
    print("\nStep 5: Create Database")
    print("  docker exec -it sql-server-2022 /opt/mssql-tools/bin/sqlcmd \\")
    print("      -S localhost -U SA -P SetPassword123! \\")
    print("      -Q \"CREATE DATABASE IT_Ops_Performance;\"")
    
    print("\nStep 6: Update Configuration")
    connection_string = "mssql+pyodbc://SA:SetPassword123!@localhost:1433/IT_Ops_Performance?driver=ODBC+Driver+17+for+SQL+Server"
    
    env_file = Path.cwd() / '.env'
    update_env(env_file, connection_string)
    
    print("✓ Configuration updated!")
    print_next_steps()

def update_env(env_file, connection_string):
    """Update .env file with SQL Server connection string"""
    if env_file.exists():
        with open(env_file) as f:
            lines = f.readlines()
        
        # Find and replace DATABASE_URL
        updated = []
        for line in lines:
            if line.startswith('DATABASE_URL='):
                updated.append(f"DATABASE_URL={connection_string}\n")
            else:
                updated.append(line)
        
        with open(env_file, 'w') as f:
            f.writelines(updated)
    else:
        # Create new .env file
        with open(env_file, 'w') as f:
            f.write(f"DATABASE_URL={connection_string}\n")

def update_env_for_sqlserver(env_file):
    """Configure for already running SQL Server"""
    print("\nEnter SQL Server Connection Details:")
    
    host = input("  Host (default: localhost): ").strip() or "localhost"
    port = input("  Port (default: 1433): ").strip() or "1433"
    instance = input("  Instance name (default: SQLEXPRESS): ").strip() or "SQLEXPRESS"
    user = input("  Username (default: SA): ").strip() or "SA"
    password = input("  Password: ").strip()
    database = input("  Database name (default: IT_Ops_Performance): ").strip() or "IT_Ops_Performance"
    
    if not password:
        print("✗ Password cannot be empty!")
        return
    
    connection_string = f"mssql+pyodbc://{user}:{password}@{host}:{port}/{database}?driver=ODBC+Driver+17+for+SQL+Server"
    
    update_env(env_file, connection_string)
    print("✓ Configuration updated!")
    print_next_steps()

def print_next_steps():
    """Print next steps for user"""
    print_header("NEXT STEPS")
    
    print("\n1. Install Python SQL Server driver:")
    print("   pip install pyodbc sqlalchemy")
    
    print("\n2. Verify SQL Server connection:")
    print("   python scripts/setup_sql_server.py")
    
    print("\n3. Start your application:")
    print("   Terminal 1: python -m app.main")
    print("   Terminal 2: python -m http.server 8080 -d web")
    print("   Terminal 3: python scripts/monitor_db_realtime.py")
    
    print("\n4. Open dashboard:")
    print("   http://localhost:8080")
    
    print("\n✓ SQL Server integration complete!")

if __name__ == '__main__':
    sys.exit(main())
