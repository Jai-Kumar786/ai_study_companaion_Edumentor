"""
Cleanup test data from database
"""

import sys
sys.path.insert(0, '.')

from src.database.database import SessionLocal
from src.database.models import User
from sqlalchemy import or_

def cleanup_test_data():
    """Remove all test users and their related data"""
    db = SessionLocal()
    try:
        # Find all test users
        test_users = db.query(User).filter(
            or_(
                User.username.like('%test%'),
                User.email.like('%test%')
            )
        ).all()
        
        print(f"Found {len(test_users)} test users to delete")
        
        for user in test_users:
            print(f"Deleting user: {user.username} ({user.email})")
            db.delete(user)
        
        db.commit()
        print(f"✅ Cleaned up {len(test_users)} test users")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error during cleanup: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    cleanup_test_data()
