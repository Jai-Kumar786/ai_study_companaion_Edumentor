"""
Comprehensive tests for all repository classes
"""

import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database.models import Base, User, StudySession, UserAnalytics, Content, Question, UserInteraction
from src.database.repository import (
    UserRepository,
    SessionRepository,
    AnalyticsRepository,
    ContentRepository,
    QuestionRepository,
    InteractionRepository
)

@pytest.fixture
def user_repo(db_session):
    """User repository fixture"""
    return UserRepository(db_session)


@pytest.fixture
def session_repo(db_session):
    """Session repository fixture"""
    return SessionRepository(db_session)


@pytest.fixture
def analytics_repo(db_session):
    """Analytics repository fixture"""
    return AnalyticsRepository(db_session)


@pytest.fixture
def content_repo(db_session):
    """Content repository fixture"""
    return ContentRepository(db_session)


@pytest.fixture
def question_repo(db_session):
    """Question repository fixture"""
    return QuestionRepository(db_session)


@pytest.fixture
def interaction_repo(db_session):
    """Interaction repository fixture"""
    return InteractionRepository(db_session)


@pytest.fixture
def sample_user(user_repo):
    """Create a sample user for testing"""
    user_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'hashed_password': 'hashed_password_123',
        'full_name': 'Test User'
    }
    return user_repo.create(user_data)


# ============================================================================
# USER REPOSITORY TESTS
# ============================================================================

class TestUserRepository:
    """Tests for UserRepository"""
    
    def test_create_user(self, user_repo):
        """Test creating a user"""
        user_data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'hashed_password': 'hashed_pass',
            'full_name': 'New User'
        }
        user = user_repo.create(user_data)
        
        assert user.id is not None
        assert user.username == 'newuser'
        assert user.email == 'new@example.com'
        assert user.is_active == True
    
    def test_get_user(self, user_repo, sample_user):
        """Test getting a user by ID"""
        user = user_repo.get(sample_user.id)
        
        assert user is not None
        assert user.id == sample_user.id
        assert user.username == sample_user.username
    
    def test_get_by_email(self, user_repo, sample_user):
        """Test getting user by email"""
        user = user_repo.get_by_email(sample_user.email)
        
        assert user is not None
        assert user.email == sample_user.email
    
    def test_get_by_username(self, user_repo, sample_user):
        """Test getting user by username"""
        user = user_repo.get_by_username(sample_user.username)
        
        assert user is not None
        assert user.username == sample_user.username
    
    def test_update_user(self, user_repo, sample_user):
        """Test updating a user"""
        updated = user_repo.update(sample_user.id, {'full_name': 'Updated Name'})
        
        assert updated is not None
        assert updated.full_name == 'Updated Name'
    
    def test_update_preferences(self, user_repo, sample_user):
        """Test updating user preferences"""
        prefs = {'theme': 'dark', 'language': 'en'}
        updated = user_repo.update_preferences(sample_user.id, prefs)
        
        assert updated is not None
        assert updated.preferences == prefs
    
    def test_deactivate_user(self, user_repo, sample_user):
        """Test deactivating a user"""
        deactivated = user_repo.deactivate_user(sample_user.id)
        
        assert deactivated is not None
        assert deactivated.is_active == False
    
    def test_activate_user(self, user_repo, sample_user):
        """Test activating a user"""
        # First deactivate
        user_repo.deactivate_user(sample_user.id)
        
        # Then activate
        activated = user_repo.activate_user(sample_user.id)
        
        assert activated is not None
        assert activated.is_active == True
    
    def test_get_active_users(self, user_repo):
        """Test getting active users"""
        # Create multiple users
        for i in range(3):
            user_repo.create({
                'username': f'user{i}',
                'email': f'user{i}@example.com',
                'hashed_password': 'pass'
            })
        
        active_users = user_repo.get_active_users()
        assert len(active_users) == 3
    
    def test_search_users(self, user_repo, sample_user):
        """Test searching users"""
        results = user_repo.search_users('test')
        
        assert len(results) > 0
        assert any(u.username == sample_user.username for u in results)
    
    def test_delete_user(self, user_repo, sample_user):
        """Test deleting a user"""
        result = user_repo.delete(sample_user.id)
        
        assert result == True
        assert user_repo.get(sample_user.id) is None


# ============================================================================
# SESSION REPOSITORY TESTS
# ============================================================================

class TestSessionRepository:
    """Tests for SessionRepository"""
    
    def test_create_session(self, session_repo, sample_user):
        """Test creating a study session"""
        session_data = {
            'session_id': 'test_session_1',
            'duration_minutes': 30,
            'topics_covered': ['math', 'science']
        }
        session = session_repo.create_session(session_data, sample_user.id)
        
        assert session.id is not None
        assert session.user_id == sample_user.id
        assert session.duration_minutes == 30
    
    def test_get_by_session_id(self, session_repo, sample_user):
        """Test getting session by session ID"""
        session_data = {'session_id': 'unique_session'}
        session = session_repo.create_session(session_data, sample_user.id)
        
        found = session_repo.get_by_session_id('unique_session')
        
        assert found is not None
        assert found.session_id == 'unique_session'
    
    def test_get_user_sessions(self, session_repo, sample_user):
        """Test getting all sessions for a user"""
        # Create multiple sessions
        for i in range(3):
            session_repo.create_session(
                {'session_id': f'session_{i}'},
                sample_user.id
            )
        
        sessions = session_repo.get_user_sessions(sample_user.id)
        assert len(sessions) == 3
    
    def test_complete_session(self, session_repo, sample_user):
        """Test completing a session"""
        session = session_repo.create_session(
            {'session_id': 'to_complete'},
            sample_user.id
        )
        
        completed = session_repo.complete_session(session.id, performance_score=0.85)
        
        assert completed is not None
        assert completed.completed_at is not None
        assert completed.performance_score == 0.85
    
    def test_update_session_metrics(self, session_repo, sample_user):
        """Test updating session metrics"""
        session = session_repo.create_session(
            {'session_id': 'metrics_test'},
            sample_user.id
        )
        
        updated = session_repo.update_session_metrics(
            session.id,
            duration_minutes=45,
            performance_score=0.9
        )
        
        assert updated is not None
        assert updated.duration_minutes == 45
        assert updated.performance_score == 0.9
    
    def test_get_active_sessions(self, session_repo, sample_user):
        """Test getting active sessions"""
        # Create active and completed sessions
        active = session_repo.create_session({'session_id': 'active'}, sample_user.id)
        completed = session_repo.create_session({'session_id': 'completed'}, sample_user.id)
        session_repo.complete_session(completed.id)
        
        active_sessions = session_repo.get_active_sessions(sample_user.id)
        
        assert len(active_sessions) == 1
        assert active_sessions[0].session_id == 'active'


# ============================================================================
# ANALYTICS REPOSITORY TESTS
# ============================================================================

class TestAnalyticsRepository:
    """Tests for AnalyticsRepository"""
    
    def test_create_for_user(self, analytics_repo, sample_user):
        """Test creating analytics for a user"""
        analytics = analytics_repo.create_for_user(sample_user.id)
        
        assert analytics.id is not None
        assert analytics.user_id == sample_user.id
        assert analytics.total_sessions == 0
    
    def test_get_by_user_id(self, analytics_repo, sample_user):
        """Test getting analytics by user ID"""
        created = analytics_repo.create_for_user(sample_user.id)
        
        found = analytics_repo.get_by_user_id(sample_user.id)
        
        assert found is not None
        assert found.id == created.id
    
    def test_update_session_metrics(self, analytics_repo, sample_user):
        """Test updating session metrics"""
        analytics_repo.create_for_user(sample_user.id)
        
        updated = analytics_repo.update_session_metrics(
            sample_user.id,
            session_duration=60,
            accuracy=0.85
        )
        
        assert updated is not None
        assert updated.total_sessions == 1
        assert updated.total_study_hours > 0
        assert updated.average_accuracy == 0.85
    
    def test_update_learning_metrics(self, analytics_repo, sample_user):
        """Test updating learning metrics"""
        analytics_repo.create_for_user(sample_user.id)
        
        updated = analytics_repo.update_learning_metrics(
            sample_user.id,
            topics_mastered=['python', 'sql'],
            learning_velocity=1.2
        )
        
        assert updated is not None
        assert updated.topics_mastered == ['python', 'sql']
        assert updated.learning_velocity == 1.2


# ============================================================================
# CONTENT REPOSITORY TESTS
# ============================================================================

class TestContentRepository:
    """Tests for ContentRepository"""
    
    def test_create_content(self, content_repo, sample_user):
        """Test creating content"""
        content_data = {
            'title': 'Test Content',
            'content_text': 'This is test content',
            'content_type': 'text'
        }
        content = content_repo.create_content(sample_user.id, content_data)
        
        assert content.id is not None
        assert content.user_id == sample_user.id
        assert content.title == 'Test Content'
    
    def test_get_user_content(self, content_repo, sample_user):
        """Test getting user content"""
        # Create multiple content items
        for i in range(3):
            content_repo.create_content(sample_user.id, {
                'title': f'Content {i}',
                'content_text': f'Text {i}',
                'content_type': 'text'
            })
        
        content_list = content_repo.get_user_content(sample_user.id)
        assert len(content_list) == 3
    
    def test_mark_as_processed(self, content_repo, sample_user):
        """Test marking content as processed"""
        content = content_repo.create_content(sample_user.id, {
            'title': 'To Process',
            'content_text': 'Text',
            'content_type': 'text'
        })
        
        processed = content_repo.mark_as_processed(content.id)
        
        assert processed is not None
        assert processed.is_processed == True
    
    def test_get_unprocessed_content(self, content_repo, sample_user):
        """Test getting unprocessed content"""
        # Create processed and unprocessed content
        processed = content_repo.create_content(sample_user.id, {
            'title': 'Processed',
            'content_text': 'Text',
            'content_type': 'text'
        })
        content_repo.mark_as_processed(processed.id)
        
        unprocessed = content_repo.create_content(sample_user.id, {
            'title': 'Unprocessed',
            'content_text': 'Text',
            'content_type': 'text'
        })
        
        unprocessed_list = content_repo.get_unprocessed_content(sample_user.id)
        
        assert len(unprocessed_list) == 1
        assert unprocessed_list[0].id == unprocessed.id


# ============================================================================
# QUESTION REPOSITORY TESTS
# ============================================================================

class TestQuestionRepository:
    """Tests for QuestionRepository"""
    
    @pytest.fixture
    def sample_session(self, session_repo, sample_user):
        """Create a sample session"""
        return session_repo.create_session(
            {'session_id': 'question_test_session'},
            sample_user.id
        )
    
    def test_create_question(self, question_repo, sample_session):
        """Test creating a question"""
        question_data = {
            'question_text': 'What is 2+2?',
            'correct_answer': '4',
            'question_type': 'multiple_choice'
        }
        question = question_repo.create_question(sample_session.id, question_data)
        
        assert question.id is not None
        assert question.session_id == sample_session.id
        assert question.question_text == 'What is 2+2?'
    
    def test_get_session_questions(self, question_repo, sample_session):
        """Test getting all questions for a session"""
        # Create multiple questions
        for i in range(3):
            question_repo.create_question(sample_session.id, {
                'question_text': f'Question {i}?',
                'correct_answer': f'Answer {i}'
            })
        
        questions = question_repo.get_session_questions(sample_session.id)
        assert len(questions) == 3
    
    def test_answer_question(self, question_repo, sample_session):
        """Test answering a question"""
        question = question_repo.create_question(sample_session.id, {
            'question_text': 'What is 2+2?',
            'correct_answer': '4'
        })
        
        answered = question_repo.answer_question(question.id, '4', time_taken=10)
        
        assert answered is not None
        assert answered.user_answer == '4'
        assert answered.is_correct == True
        assert answered.time_taken_seconds == 10
    
    def test_get_unanswered_questions(self, question_repo, sample_session):
        """Test getting unanswered questions"""
        # Create answered and unanswered questions
        answered = question_repo.create_question(sample_session.id, {
            'question_text': 'Answered?',
            'correct_answer': 'yes'
        })
        question_repo.answer_question(answered.id, 'yes')
        
        unanswered = question_repo.create_question(sample_session.id, {
            'question_text': 'Unanswered?',
            'correct_answer': 'no'
        })
        
        unanswered_list = question_repo.get_unanswered_questions(sample_session.id)
        
        assert len(unanswered_list) == 1
        assert unanswered_list[0].id == unanswered.id


# ============================================================================
# INTERACTION REPOSITORY TESTS
# ============================================================================

class TestInteractionRepository:
    """Tests for InteractionRepository"""
    
    def test_track_interaction(self, interaction_repo, sample_user):
        """Test tracking an interaction"""
        interaction = interaction_repo.track_interaction(
            sample_user.id,
            'click',
            {'button': 'submit'},
            page='home'
        )
        
        assert interaction.id is not None
        assert interaction.user_id == sample_user.id
        assert interaction.interaction_type == 'click'
    
    def test_get_user_interactions(self, interaction_repo, sample_user):
        """Test getting user interactions"""
        # Create multiple interactions
        for i in range(3):
            interaction_repo.track_interaction(
                sample_user.id,
                'click',
                {'action': f'action_{i}'}
            )
        
        interactions = interaction_repo.get_user_interactions(sample_user.id)
        assert len(interactions) == 3
    
    def test_get_interactions_by_type(self, interaction_repo, sample_user):
        """Test getting interactions by type"""
        # Create different types
        interaction_repo.track_interaction(sample_user.id, 'click', {})
        interaction_repo.track_interaction(sample_user.id, 'click', {})
        interaction_repo.track_interaction(sample_user.id, 'view', {})
        
        clicks = interaction_repo.get_interactions_by_type(sample_user.id, 'click')
        
        assert len(clicks) == 2
    
    def test_get_interaction_summary(self, interaction_repo, sample_user):
        """Test getting interaction summary"""
        # Create various interactions
        interaction_repo.track_interaction(sample_user.id, 'click', {}, page='home')
        interaction_repo.track_interaction(sample_user.id, 'view', {}, page='dashboard')
        
        summary = interaction_repo.get_interaction_summary(sample_user.id)
        
        assert summary['user_id'] == sample_user.id
        assert summary['total_interactions'] == 2
        assert 'click' in summary['by_type']
        assert 'view' in summary['by_type']


# ============================================================================
# BASE REPOSITORY TESTS
# ============================================================================

class TestBaseRepository:
    """Tests for BaseRepository generic methods"""
    
    def test_count(self, user_repo):
        """Test counting records"""
        # Create users
        for i in range(5):
            user_repo.create({
                'username': f'user{i}',
                'email': f'user{i}@example.com',
                'hashed_password': 'pass'
            })
        
        count = user_repo.count()
        assert count == 5
    
    def test_exists(self, user_repo, sample_user):
        """Test checking if record exists"""
        assert user_repo.exists(sample_user.id) == True
        assert user_repo.exists(99999) == False
    
    def test_filter_by(self, user_repo, sample_user):
        """Test filtering records"""
        results = user_repo.filter_by(username=sample_user.username)
        
        assert len(results) == 1
        assert results[0].username == sample_user.username
    
    def test_get_or_create(self, user_repo):
        """Test get or create functionality"""
        # First call should create
        user1, created1 = user_repo.get_or_create(
            username='getorcreate',
            defaults={'email': 'test@example.com', 'hashed_password': 'pass'}
        )
        
        assert created1 == True
        assert user1.username == 'getorcreate'
        
        # Second call should get existing
        user2, created2 = user_repo.get_or_create(
            username='getorcreate',
            defaults={'email': 'different@example.com', 'hashed_password': 'pass'}
        )
        
        assert created2 == False
        assert user2.id == user1.id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
