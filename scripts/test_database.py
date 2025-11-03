"""
Comprehensive database testing script
Tests all repository CRUD operations
"""

import sys
sys.path.insert(0, '.')

from src.database.database import SessionLocal, check_db_connection, get_db_info
from src.database.repository import (
    UserRepository,
    SessionRepository,
    AnalyticsRepository,
    ContentRepository,
    QuestionRepository,
    InteractionRepository
)
from src.database.schemas import UserCreate, StudySessionCreate
from datetime import datetime
import traceback


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)


def print_success(text):
    """Print success message"""
    print(f"[PASS] {text}")


def print_error(text):
    """Print error message"""
    print(f"[FAIL] {text}")


def print_info(text):
    """Print info message"""
    print(f"[INFO] {text}")


def test_database_connection():
    """Test database connection"""
    print_header("TEST 1: Database Connection")
    
    try:
        if check_db_connection():
            print_success("Database connection successful")
            
            info = get_db_info()
            print_info(f"Database URL: {info['url']}")
            print_info(f"PostgreSQL Version: {info['version']}")
            print_info(f"Pool Size: {info['pool_size']}")
            print_info(f"Max Overflow: {info['max_overflow']}")
            return True
        else:
            print_error("Database connection failed")
            return False
    except Exception as e:
        print_error(f"Connection test failed: {e}")
        traceback.print_exc()
        return False


def test_user_repository():
    """Test UserRepository CRUD operations"""
    print_header("TEST 2: User Repository CRUD Operations")
    
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        
        # CREATE
        print("\n[TEST] Testing CREATE operation...")
        user_data = UserCreate(
            username="test_user_db",
            email="test_db@example.com",
            password="Test123!",
            full_name="Test Database User"
        )
        user = user_repo.create_user(user_data)
        print_success(f"User created: ID={user.id}, Username={user.username}")
        
        # READ
        print("\n[TEST] Testing READ operations...")
        
        # Get by ID
        retrieved_user = user_repo.get(user.id)
        assert retrieved_user.id == user.id
        print_success(f"Get by ID: Found user {retrieved_user.username}")
        
        # Get by email
        user_by_email = user_repo.get_by_email(user.email)
        assert user_by_email.id == user.id
        print_success(f"Get by email: Found user {user_by_email.username}")
        
        # Get by username
        user_by_username = user_repo.get_by_username(user.username)
        assert user_by_username.id == user.id
        print_success(f"Get by username: Found user {user_by_username.username}")
        
        # Get all users
        all_users = user_repo.get_multi(limit=10)
        print_success(f"Get all: Found {len(all_users)} users")
        
        # UPDATE
        print("\n[TEST] Testing UPDATE operation...")
        updated_user = user_repo.update(user.id, {
            "full_name": "Updated Test User",
            "preferences": {"theme": "dark", "language": "en"}
        })
        assert updated_user.full_name == "Updated Test User"
        assert updated_user.preferences["theme"] == "dark"
        print_success(f"User updated: {updated_user.full_name}")
        
        # Authenticate
        print("\n[TEST] Testing AUTHENTICATE operation...")
        auth_user = user_repo.authenticate(user.username, "Test123!")
        assert auth_user is not None
        print_success(f"Authentication successful for {auth_user.username}")
        
        # DELETE
        print("\n[TEST] Testing DELETE operation...")
        user_repo.delete(user.id)
        deleted_user = user_repo.get(user.id)
        assert deleted_user is None
        print_success("User deleted successfully")
        
        print_success("\n[SUCCESS] All User Repository tests passed!")
        return True
        
    except Exception as e:
        print_error(f"User Repository test failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()


def test_session_repository():
    """Test SessionRepository CRUD operations"""
    print_header("TEST 3: Session Repository CRUD Operations")
    
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        session_repo = SessionRepository(db)
        
        # Create test user
        print("\n📝 Creating test user...")
        user_data = UserCreate(
            username="session_test_user",
            email="session_test@example.com",
            password="Test123!",
            full_name="Session Test User"
        )
        user = user_repo.create_user(user_data)
        print_success(f"Test user created: ID={user.id}")
        
        # CREATE Session
        print("\n📝 Testing CREATE session...")
        session_data = StudySessionCreate(
            session_id="test_session_001",
            user_id=user.id,
            duration_minutes=45,
            topics_covered=["python", "sql"],
            difficulty_level="intermediate"
        )
        session = session_repo.create_session(session_data, user.id)
        print_success(f"Session created: ID={session.id}, Session ID={session.session_id}")
        
        # READ Session
        print("\n📖 Testing READ session...")
        retrieved_session = session_repo.get(session.id)
        assert retrieved_session.id == session.id
        print_success(f"Session retrieved: {retrieved_session.session_id}")
        
        # Get user sessions
        user_sessions = session_repo.get_user_sessions(user.id)
        assert len(user_sessions) > 0
        print_success(f"User sessions: Found {len(user_sessions)} sessions")
        
        # UPDATE Session
        print("\n✏️  Testing UPDATE session...")
        session_repo.update_session_metrics(
            session.id,
            duration_minutes=60,
            performance_score=0.85,
            topics_covered=["python", "sql", "algorithms"]
        )
        updated_session = session_repo.get(session.id)
        assert updated_session.duration_minutes == 60
        assert updated_session.performance_score == 0.85
        print_success(f"Session updated: Duration={updated_session.duration_minutes}min, Score={updated_session.performance_score}")
        
        # Complete session
        print("\n✅ Testing COMPLETE session...")
        session_repo.complete_session(session.id, performance_score=0.90)
        completed_session = session_repo.get(session.id)
        assert completed_session.completed_at is not None
        print_success(f"Session completed at: {completed_session.completed_at}")
        
        # DELETE
        print("\n🗑️  Testing DELETE session...")
        session_repo.delete(session.id)
        deleted_session = session_repo.get(session.id)
        assert deleted_session is None
        print_success("Session deleted successfully")
        
        # Cleanup
        user_repo.delete(user.id)
        
        print_success("\n✅ All Session Repository tests passed!")
        return True
        
    except Exception as e:
        print_error(f"Session Repository test failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()


def test_analytics_repository():
    """Test AnalyticsRepository CRUD operations"""
    print_header("TEST 4: Analytics Repository CRUD Operations")
    
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        analytics_repo = AnalyticsRepository(db)
        
        # Create test user
        print("\n📝 Creating test user...")
        user_data = UserCreate(
            username="analytics_test_user",
            email="analytics_test@example.com",
            password="Test123!",
            full_name="Analytics Test User"
        )
        user = user_repo.create_user(user_data)
        print_success(f"Test user created: ID={user.id}")
        print_info("Analytics automatically created with user")
        
        # READ Analytics (already created by create_user)
        print("\n📖 Testing READ analytics...")
        retrieved_analytics = analytics_repo.get_by_user_id(user.id)
        assert retrieved_analytics is not None
        assert retrieved_analytics.user_id == user.id
        print_success(f"Analytics retrieved for user {user.id}")
        
        # UPDATE Analytics
        print("\n✏️  Testing UPDATE analytics...")
        analytics_repo.update_session_metrics(
            user.id,
            session_duration=45,
            accuracy=0.85
        )
        updated_analytics = analytics_repo.get_by_user_id(user.id)
        assert updated_analytics.total_sessions == 1
        print_success(f"Analytics updated: Sessions={updated_analytics.total_sessions}, Accuracy={updated_analytics.average_accuracy}")
        
        # Update learning metrics
        print("\n📊 Testing UPDATE learning metrics...")
        analytics_repo.update_learning_metrics(
            user.id,
            topics_mastered=["python", "sql"],
            weak_areas=["algorithms"],
            learning_velocity=1.2,
            consistency_score=0.85
        )
        updated_analytics = analytics_repo.get_by_user_id(user.id)
        assert len(updated_analytics.topics_mastered) == 2
        print_success(f"Learning metrics updated: Mastered={len(updated_analytics.topics_mastered)} topics")
        
        # Get summary
        print("\n📈 Testing GET summary...")
        summary = analytics_repo.get_analytics_summary(user.id)
        print_success(f"Summary retrieved: {summary}")
        
        # Cleanup
        user_repo.delete(user.id)
        
        print_success("\n✅ All Analytics Repository tests passed!")
        return True
        
    except Exception as e:
        print_error(f"Analytics Repository test failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()


def test_content_repository():
    """Test ContentRepository CRUD operations"""
    print_header("TEST 5: Content Repository CRUD Operations")
    
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        content_repo = ContentRepository(db)
        
        # Create test user
        print("\n📝 Creating test user...")
        user_data = UserCreate(
            username="content_test_user",
            email="content_test@example.com",
            password="Test123!",
            full_name="Content Test User"
        )
        user = user_repo.create_user(user_data)
        print_success(f"Test user created: ID={user.id}")
        
        # CREATE Content
        print("\n📝 Testing CREATE content...")
        content = content_repo.create_content(user.id, {
            "title": "Python Basics",
            "content_text": "Python is a high-level programming language...",
            "content_type": "text",
            "tags": ["python", "programming", "basics"]
        })
        print_success(f"Content created: ID={content.id}, Title={content.title}")
        
        # READ Content
        print("\n📖 Testing READ content...")
        retrieved_content = content_repo.get(content.id)
        assert retrieved_content.id == content.id
        print_success(f"Content retrieved: {retrieved_content.title}")
        
        # Get user content
        user_content = content_repo.get_user_content(user.id)
        assert len(user_content) > 0
        print_success(f"User content: Found {len(user_content)} items")
        
        # UPDATE Content
        print("\n✏️  Testing UPDATE content...")
        updated_content = content_repo.update(content.id, {
            "title": "Python Advanced",
            "tags": ["python", "advanced"]
        })
        assert updated_content.title == "Python Advanced"
        print_success(f"Content updated: {updated_content.title}")
        
        # Mark as processed
        print("\n✅ Testing MARK AS PROCESSED...")
        content_repo.mark_as_processed(content.id)
        processed_content = content_repo.get(content.id)
        assert processed_content.is_processed == True
        print_success("Content marked as processed")
        
        # Search by tags
        print("\n🔍 Testing SEARCH by tags...")
        search_results = content_repo.search_by_tags(user.id, ["python"])
        assert len(search_results) > 0
        print_success(f"Search results: Found {len(search_results)} items")
        
        # DELETE
        print("\n🗑️  Testing DELETE content...")
        content_repo.delete(content.id)
        deleted_content = content_repo.get(content.id)
        assert deleted_content is None
        print_success("Content deleted successfully")
        
        # Cleanup
        user_repo.delete(user.id)
        
        print_success("\n✅ All Content Repository tests passed!")
        return True
        
    except Exception as e:
        print_error(f"Content Repository test failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()


def test_question_repository():
    """Test QuestionRepository CRUD operations"""
    print_header("TEST 6: Question Repository CRUD Operations")
    
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        session_repo = SessionRepository(db)
        question_repo = QuestionRepository(db)
        
        # Create test user and session
        print("\n📝 Creating test user and session...")
        user_data = UserCreate(
            username="question_test_user",
            email="question_test@example.com",
            password="Test123!",
            full_name="Question Test User"
        )
        user = user_repo.create_user(user_data)
        
        session_data = StudySessionCreate(
            session_id="question_test_session",
            user_id=user.id,
            duration_minutes=30,
            topics_covered=["math"],
            difficulty_level="easy"
        )
        session = session_repo.create_session(session_data, user.id)
        print_success(f"Test user and session created")
        
        # CREATE Question
        print("\n📝 Testing CREATE question...")
        question = question_repo.create_question(session.id, {
            "question_text": "What is 2 + 2?",
            "correct_answer": "4",
            "question_type": "multiple_choice",
            "difficulty": "easy",
            "options": ["2", "3", "4", "5"]
        })
        print_success(f"Question created: ID={question.id}")
        
        # READ Question
        print("\n📖 Testing READ question...")
        retrieved_question = question_repo.get(question.id)
        assert retrieved_question.id == question.id
        print_success(f"Question retrieved: {retrieved_question.question_text}")
        
        # Get session questions
        session_questions = question_repo.get_session_questions(session.id)
        assert len(session_questions) > 0
        print_success(f"Session questions: Found {len(session_questions)} questions")
        
        # ANSWER Question
        print("\n✅ Testing ANSWER question...")
        answered_question = question_repo.answer_question(
            question.id,
            user_answer="4",
            time_taken=15
        )
        assert answered_question.is_correct == True
        print_success(f"Question answered: Correct={answered_question.is_correct}")
        
        # Get statistics
        print("\n📊 Testing GET statistics...")
        stats = question_repo.get_question_statistics(session.id)
        print_success(f"Statistics: {stats}")
        
        # DELETE
        print("\n🗑️  Testing DELETE question...")
        question_repo.delete(question.id)
        deleted_question = question_repo.get(question.id)
        assert deleted_question is None
        print_success("Question deleted successfully")
        
        # Cleanup
        session_repo.delete(session.id)
        user_repo.delete(user.id)
        
        print_success("\n✅ All Question Repository tests passed!")
        return True
        
    except Exception as e:
        print_error(f"Question Repository test failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()


def test_interaction_repository():
    """Test InteractionRepository CRUD operations"""
    print_header("TEST 7: Interaction Repository CRUD Operations")
    
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        interaction_repo = InteractionRepository(db)
        
        # Create test user
        print("\n📝 Creating test user...")
        user_data = UserCreate(
            username="interaction_test_user",
            email="interaction_test@example.com",
            password="Test123!",
            full_name="Interaction Test User"
        )
        user = user_repo.create_user(user_data)
        print_success(f"Test user created: ID={user.id}")
        
        # CREATE Interaction
        print("\n📝 Testing CREATE interaction...")
        interaction = interaction_repo.track_interaction(
            user.id,
            interaction_type="click",
            interaction_data={"button": "submit", "page": "quiz"},
            session_id="test_session",
            page="quiz_page"
        )
        print_success(f"Interaction created: ID={interaction.id}, Type={interaction.interaction_type}")
        
        # READ Interaction
        print("\n📖 Testing READ interaction...")
        retrieved_interaction = interaction_repo.get(interaction.id)
        assert retrieved_interaction.id == interaction.id
        print_success(f"Interaction retrieved: {retrieved_interaction.interaction_type}")
        
        # Get user interactions
        user_interactions = interaction_repo.get_user_interactions(user.id, limit=10)
        assert len(user_interactions) > 0
        print_success(f"User interactions: Found {len(user_interactions)} interactions")
        
        # Get by type
        print("\n🔍 Testing GET by type...")
        click_interactions = interaction_repo.get_interactions_by_type(user.id, "click")
        assert len(click_interactions) > 0
        print_success(f"Click interactions: Found {len(click_interactions)} interactions")
        
        # Get summary
        print("\n📊 Testing GET summary...")
        summary = interaction_repo.get_interaction_summary(user.id)
        print_success(f"Summary: {summary}")
        
        # DELETE
        print("\n🗑️  Testing DELETE interaction...")
        interaction_repo.delete(interaction.id)
        deleted_interaction = interaction_repo.get(interaction.id)
        assert deleted_interaction is None
        print_success("Interaction deleted successfully")
        
        # Cleanup
        user_repo.delete(user.id)
        
        print_success("\n✅ All Interaction Repository tests passed!")
        return True
        
    except Exception as e:
        print_error(f"Interaction Repository test failed: {e}")
        traceback.print_exc()
        return False
    finally:
        db.close()


def main():
    """Run all database tests"""
    print("\n" + "=" * 80)
    print("  DATABASE COMPREHENSIVE TESTING")
    print("=" * 80)
    
    results = {
        "Database Connection": test_database_connection(),
        "User Repository": test_user_repository(),
        "Session Repository": test_session_repository(),
        "Analytics Repository": test_analytics_repository(),
        "Content Repository": test_content_repository(),
        "Question Repository": test_question_repository(),
        "Interaction Repository": test_interaction_repository()
    }
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "=" * 80)
    print(f"  TOTAL: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    print("=" * 80)
    
    if passed == total:
        print("\n🎉 All database tests passed successfully!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
