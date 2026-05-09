#!/usr/bin/env python
"""
SQL Server Setup & Verification Script
Tests connection and initializes database tables
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent / '.env'
load_dotenv(env_path)

def check_dependencies():
    """Check if required packages are installed"""
    print("\n" + "="*60)
    print("CHECKING DEPENDENCIES")
    print("="*60)
    
    packages = {
        'sqlalchemy': 'SQLAlchemy',
        'pyodbc': 'pyodbc (SQL Server driver)',
        'pydantic': 'Pydantic'
    }
    
    missing = []
    for module, name in packages.items():
        try:
            __import__(module)
            print(f"✓ {name} is installed")
        except ImportError:
            print(f"✗ {name} is NOT installed")
            missing.append(module)
    
    if missing:
        print(f"\n⚠ Install missing packages:")
        print(f"  pip install {' '.join(missing)}")
        return False
    return True

def check_connection():
    """Test SQL Server connection"""
    print("\n" + "="*60)
    print("TESTING SQL SERVER CONNECTION")
    print("="*60)
    
    try:
        from sqlalchemy import create_engine, text
        from app.config import settings
        
        print(f"Database URL: {settings.database_url[:50]}...")
        print("Attempting connection...")
        
        engine = create_engine(settings.database_url)
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT @@version"))
            version = result.fetchone()
            print(f"✓ Connected to SQL Server!")
            print(f"  Version: {version[0][:100]}...")
            return True
            
    except ModuleNotFoundError as e:
        print(f"✗ Missing module: {e}")
        return False
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print("\nTroubleshooting:")
        print("1. Verify SQL Server is running")
        print("2. Check DATABASE_URL in .env file")
        print("3. Ensure ODBC Driver 17 is installed")
        return False

def create_tables():
    """Create database schema"""
    print("\n" + "="*60)
    print("CREATING DATABASE SCHEMA")
    print("="*60)
    
    try:
        from sqlalchemy import create_engine, text
        from app.config import settings
        
        engine = create_engine(settings.database_url)
        
        # SQL to create tables
        create_table_sql = """
        IF OBJECT_ID('dim_ticket', 'U') IS NULL
        CREATE TABLE dim_ticket (
            ticket_id VARCHAR(50) PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            priority VARCHAR(50),
            team VARCHAR(100),
            category VARCHAR(100),
            status VARCHAR(50),
            created_at DATETIME DEFAULT GETDATE(),
            updated_at DATETIME DEFAULT GETDATE(),
            source_system VARCHAR(100)
        );
        
        IF OBJECT_ID('employee', 'U') IS NULL
        CREATE TABLE employee (
            employee_id INT PRIMARY KEY,
            name VARCHAR(255),
            email VARCHAR(255),
            department VARCHAR(100),
            role VARCHAR(100)
        );
        
        IF OBJECT_ID('dim_employee', 'U') IS NULL
        CREATE TABLE dim_employee (
            employee_id INT PRIMARY KEY,
            full_name VARCHAR(255),
            email VARCHAR(255),
            department VARCHAR(100),
            title VARCHAR(100),
            manager_id INT,
            start_date DATETIME
        );
        
        IF OBJECT_ID('ticket', 'U') IS NULL
        CREATE TABLE ticket (
            id INT PRIMARY KEY IDENTITY(1,1),
            ticket_id VARCHAR(50),
            title VARCHAR(255),
            description TEXT,
            priority VARCHAR(50),
            status VARCHAR(50),
            created_at DATETIME DEFAULT GETDATE(),
            updated_at DATETIME DEFAULT GETDATE()
        );
        
        IF OBJECT_ID('fact_tickets_daily', 'U') IS NULL
        CREATE TABLE fact_tickets_daily (
            date_key INT,
            total_tickets INT,
            open_tickets INT,
            closed_tickets INT,
            avg_resolution_time FLOAT,
            created_at DATETIME DEFAULT GETDATE()
        );
        """
        
        with engine.connect() as conn:
            for statement in create_table_sql.split(';'):
                if statement.strip():
                    conn.execute(text(statement))
            conn.commit()
            print("✓ Database schema created successfully!")
            
        # Verify tables
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT name FROM sys.objects 
                WHERE type='U' AND name IN ('dim_ticket', 'employee', 'dim_employee', 'ticket', 'fact_tickets_daily')
            """))
            tables = [row[0] for row in result]
            print(f"✓ Tables created: {', '.join(tables)}")
            
        return True
        
    except Exception as e:
        print(f"✗ Failed to create tables: {e}")
        return False

def insert_sample_data():
    """Insert sample data for testing"""
    print("\n" + "="*60)
    print("INSERTING SAMPLE DATA")
    print("="*60)
    
    try:
        from sqlalchemy import create_engine, text
        from app.config import settings
        
        engine = create_engine(settings.database_url)
        
        # Sample data
        sample_data = """
        -- Insert sample employees
        INSERT INTO employee (employee_id, name, email, department, role) 
        VALUES 
        (1, 'John Smith', 'john.smith@company.com', 'IT Operations', 'Senior Engineer'),
        (2, 'Sarah Johnson', 'sarah.johnson@company.com', 'DevOps', 'Engineer'),
        (3, 'Mike Chen', 'mike.chen@company.com', 'Infrastructure', 'Manager'),
        (4, 'Lisa Williams', 'lisa.williams@company.com', 'Support', 'Specialist'),
        (5, 'Robert Brown', 'robert.brown@company.com', 'IT Operations', 'Technician');
        
        -- Insert sample tickets
        INSERT INTO dim_ticket (ticket_id, title, priority, team, category, status, source_system)
        VALUES 
        ('JIRA-001', 'Database performance issue', 'High', 'IT Operations', 'Infrastructure', 'Open', 'Jira'),
        ('JIRA-002', 'Network latency problem', 'Medium', 'DevOps', 'Network', 'In Progress', 'Jira'),
        ('JIRA-003', 'Server memory upgrade', 'Low', 'Infrastructure', 'Maintenance', 'Open', 'Jira'),
        ('JIRA-004', 'SSL certificate renewal', 'High', 'Security', 'Security', 'Closed', 'Jira'),
        ('JIRA-005', 'User access provisioning', 'Medium', 'Support', 'Access', 'In Progress', 'Jira');
        """
        
        with engine.connect() as conn:
            for statement in sample_data.split(';'):
                if statement.strip():
                    try:
                        conn.execute(text(statement))
                    except:
                        pass  # Ignore duplicate key errors
            conn.commit()
            
        # Verify data
        with engine.connect() as conn:
            emp_count = conn.execute(text("SELECT COUNT(*) FROM employee")).fetchone()[0]
            ticket_count = conn.execute(text("SELECT COUNT(*) FROM dim_ticket")).fetchone()[0]
            
            print(f"✓ Inserted sample data:")
            print(f"  - {emp_count} employees")
            print(f"  - {ticket_count} tickets")
            
        return True
        
    except Exception as e:
        print(f"⚠ Sample data insertion skipped: {e}")
        return True  # Don't fail on this

def main():
    """Run all checks"""
    print("\n" + "="*60)
    print("SQL SERVER SETUP & VERIFICATION")
    print("="*60)
    
    # Run checks
    steps = [
        ("Checking dependencies", check_dependencies),
        ("Testing connection", check_connection),
        ("Creating schema", create_tables),
        ("Inserting sample data", insert_sample_data)
    ]
    
    results = []
    for step_name, step_func in steps:
        try:
            result = step_func()
            results.append((step_name, result))
        except Exception as e:
            print(f"✗ {step_name} failed: {e}")
            results.append((step_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    for step_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {step_name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\nResult: {passed}/{total} steps completed")
    
    if passed == total:
        print("\n✓ SQL Server is ready! Your application can now connect.")
        print("\nNext steps:")
        print("1. Start backend: python -m app.main")
        print("2. Start frontend: python -m http.server 8080 -d web")
        print("3. Monitor database: python scripts/monitor_db_realtime.py")
    else:
        print("\n⚠ Some steps failed. Please review the errors above.")
    
    return 0 if passed == total else 1

if __name__ == '__main__':
    sys.exit(main())
