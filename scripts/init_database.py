"""
Database initialization script
Creates all tables and optionally seeds with sample data
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database.database import engine, Base, check_db_connection, get_db_info, init_db
from src.database import models
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main function to initialize database"""
    
    print("=" * 80)
    print("DATABASE INITIALIZATION")
    print("=" * 80)
    print()
    
    # Step 1: Check database connection
    print("Step 1: Checking database connection...")
    if not check_db_connection():
        print("❌ Failed to connect to database!")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. Database 'edumentor' exists")
        print("3. User credentials in .env are correct")
        print("\nTo create database, run:")
        print("  psql -U postgres")
        print("  CREATE DATABASE edumentor;")
        print("  CREATE USER edumentor_user WITH PASSWORD 'edumentor_pass';")
        print("  GRANT ALL PRIVILEGES ON DATABASE edumentor TO edumentor_user;")
        return 1
    
    print("✅ Database connection successful!")
    print()
    
    # Step 2: Display database info
    print("Step 2: Database information...")
    db_info = get_db_info()
    for key, value in db_info.items():
        print(f"  {key}: {value}")
    print()
    
    # Step 3: Create tables
    print("Step 3: Creating database tables...")
    try:
        init_db()
        print("✅ All tables created successfully!")
        print()
        
        # List created tables
        print("Created tables:")
        for table_name in Base.metadata.tables.keys():
            print(f"  ✓ {table_name}")
        print()
        
    except Exception as e:
        print(f"❌ Failed to create tables: {e}")
        logger.error(f"Table creation failed: {e}", exc_info=True)
        return 1
    
    # Step 4: Verify tables
    print("Step 4: Verifying tables...")
    try:
        from sqlalchemy import inspect
        inspector = inspect(engine)
        table_names = inspector.get_table_names()
        
        expected_tables = [
            'users',
            'study_sessions',
            'user_analytics',
            'content',
            'questions',
            'user_interactions'
        ]
        
        all_present = True
        for table in expected_tables:
            if table in table_names:
                print(f"  ✓ {table}")
            else:
                print(f"  ✗ {table} (missing)")
                all_present = False
        
        if all_present:
            print("\n✅ All tables verified successfully!")
        else:
            print("\n⚠️ Some tables are missing!")
            return 1
            
    except Exception as e:
        print(f"❌ Failed to verify tables: {e}")
        logger.error(f"Table verification failed: {e}", exc_info=True)
        return 1
    
    print()
    print("=" * 80)
    print("DATABASE INITIALIZATION COMPLETE!")
    print("=" * 80)
    print()
    print("Next steps:")
    print("1. Run 'python scripts/seed_database.py' to add sample data (optional)")
    print("2. Start the API server: 'uvicorn src.main:app --reload'")
    print("3. Start the frontend: 'streamlit run src/frontend/app.py'")
    print()
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
