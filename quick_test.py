"""Quick test to verify imports work"""
import sys
print("Testing imports...")

try:
    from src.database.repository import (
        UserRepository,
        SessionRepository,
        AnalyticsRepository,
        ContentRepository,
        QuestionRepository,
        InteractionRepository
    )
    print("✓ All repository imports successful!")
    
    from src.database.schemas import (
        UserCreate,
        StudySessionCreate,
        UserAnalyticsCreate,
        ContentCreate,
        QuestionCreate,
        UserInteractionCreate
    )
    print("✓ All schema imports successful!")
    
    print("\n✓✓✓ All imports working correctly! ✓✓✓")
    sys.exit(0)
    
except Exception as e:
    print(f"\n✗ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
