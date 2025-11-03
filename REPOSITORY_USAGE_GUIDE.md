# Repository Usage Guide

## Quick Reference for Using the Repository Pattern

### Table of Contents
1. [Basic Setup](#basic-setup)
2. [User Repository](#user-repository)
3. [Session Repository](#session-repository)
4. [Analytics Repository](#analytics-repository)
5. [Content Repository](#content-repository)
6. [Question Repository](#question-repository)
7. [Interaction Repository](#interaction-repository)
8. [Best Practices](#best-practices)

---

## Basic Setup

### Import Repositories
```python
from src.database.repository import (
    UserRepository,
    SessionRepository,
    AnalyticsRepository,
    ContentRepository,
    QuestionRepository,
    InteractionRepository
)
from src.database.database import get_db
```

### Using with FastAPI
```python
from fastapi import Depends
from sqlalchemy.orm import Session

@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user_repo = UserRepository(db)
    user = user_repo.get(user_id)
    return user
```

### Using in Scripts
```python
from src.database.database import SessionLocal

def main():
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        # Your code here
    finally:
        db.close()
```

---

## User Repository

### Create a User
```python
user_repo = UserRepository(db)

# Simple creation
user = user_repo.create({
    'username': 'john_doe',
    'email': 'john@example.com',
    'hashed_password': 'hashed_password_here',
    'full_name': 'John Doe'
})

# With UserCreate schema (recommended)
from src.database.schemas import UserCreate

user_data = UserCreate(
    username='john_doe',
    email='john@example.com',
    password='plain_password',  # Will be hashed
    full_name='John Doe'
)
user = user_repo.create_user(user_data)
```

### Get User
```python
# By ID
user = user_repo.get(user_id)

# By email
user = user_repo.get_by_email('john@example.com')

# By username
user = user_repo.get_by_username('john_doe')

# With analytics (eager loading)
user = user_repo.get_with_analytics(user_id)

# With recent sessions
user = user_repo.get_with_sessions(user_id, limit=10)
```

### Update User
```python
# Update fields
updated_user = user_repo.update(user_id, {
    'full_name': 'John Smith',
    'preferences': {'theme': 'dark'}
})

# Update preferences only
user_repo.update_preferences(user_id, {
    'language': 'en',
    'notifications': True
})

# Update last login
user_repo.update_last_login(user_id)

# Change password
user_repo.change_password(user_id, 'new_password')
```

### Authenticate User
```python
user = user_repo.authenticate('john_doe', 'password123')
if user:
    print("Authentication successful!")
else:
    print("Invalid credentials")
```

### Search and Filter
```python
# Search users
users = user_repo.search_users('john')

# Get active users
active_users = user_repo.get_active_users(skip=0, limit=20)

# Get superusers
admins = user_repo.get_superusers()
```

### User Management
```python
# Deactivate user
user_repo.deactivate_user(user_id)

# Activate user
user_repo.activate_user(user_id)

# Delete user (hard delete)
user_repo.delete(user_id)

# Get user statistics
stats = user_repo.get_user_stats(user_id)
```

---

## Session Repository

### Create Session
```python
session_repo = SessionRepository(db)

from src.database.schemas import SessionCreate

session_data = SessionCreate(
    session_id='session_123',  # Optional, auto-generated if not provided
    duration_minutes=45,
    topics_covered=['python', 'sql'],
    difficulty_level='intermediate'
)

session = session_repo.create_session(session_data, user_id)
```

### Get Sessions
```python
# By session ID
session = session_repo.get_by_session_id('session_123')

# By database ID
session = session_repo.get(session_id)

# With questions (eager loading)
session = session_repo.get_with_questions(session_id)

# All user sessions
sessions = session_repo.get_user_sessions(user_id, skip=0, limit=20)

# Active sessions only
active = session_repo.get_active_sessions(user_id)

# Recent sessions (last 7 days)
recent = session_repo.get_recent_sessions(user_id, days=7)

# By topic
python_sessions = session_repo.get_sessions_by_topic(user_id, 'python')
```

### Update Session
```python
# Complete session
session_repo.complete_session(session_id, performance_score=0.85)

# Update metrics
session_repo.update_session_metrics(
    session_id,
    duration_minutes=60,
    performance_score=0.9,
    topics_covered=['python', 'sql', 'algorithms']
)

# Add question to session
session_repo.add_question_to_session(session_id, {
    'question': 'What is Python?',
    'answer': 'A programming language'
})
```

### Session Statistics
```python
# Get session statistics
stats = session_repo.get_session_statistics(session_id)
# Returns: total_questions, correct_answers, accuracy, avg_time, etc.

# Get user session summary
summary = session_repo.get_user_session_summary(user_id)
# Returns: total_sessions, completed, active, total_time, avg_performance
```

### Cleanup
```python
# Delete old sessions (older than 90 days)
deleted_count = session_repo.delete_old_sessions(user_id, days=90)
```

---

## Analytics Repository

### Create Analytics
```python
analytics_repo = AnalyticsRepository(db)

# Create for new user
analytics = analytics_repo.create_for_user(user_id)
```

### Get Analytics
```python
# Get by user ID
analytics = analytics_repo.get_by_user_id(user_id)

# Get summary
summary = analytics_repo.get_analytics_summary(user_id)
```

### Update Analytics
```python
# Update after session
analytics_repo.update_session_metrics(
    user_id,
    session_duration=60,  # minutes
    accuracy=0.85
)

# Update learning metrics
analytics_repo.update_learning_metrics(
    user_id,
    topics_mastered=['python', 'sql'],
    weak_areas=['algorithms'],
    learning_velocity=1.2,
    consistency_score=0.85
)
```

---

## Content Repository

### Create Content
```python
content_repo = ContentRepository(db)

content = content_repo.create_content(user_id, {
    'title': 'Python Basics',
    'content_text': 'Python is a high-level programming language...',
    'content_type': 'text',
    'tags': ['python', 'programming', 'basics']
})
```

### Get Content
```python
# All user content
content_list = content_repo.get_user_content(user_id, skip=0, limit=20)

# Filter by type
text_content = content_repo.get_user_content(
    user_id,
    content_type='text'
)

# Get unprocessed content
unprocessed = content_repo.get_unprocessed_content(user_id)
```

### Search Content
```python
# Search by tags
results = content_repo.search_by_tags(user_id, ['python', 'basics'])

# Full-text search
results = content_repo.search_content(user_id, 'programming')
```

### Update Content
```python
# Mark as processed
content_repo.mark_as_processed(content_id)

# Update content
content_repo.update(content_id, {
    'title': 'Updated Title',
    'tags': ['python', 'advanced']
})
```

---

## Question Repository

### Create Question
```python
question_repo = QuestionRepository(db)

question = question_repo.create_question(session_id, {
    'question_text': 'What is 2+2?',
    'correct_answer': '4',
    'question_type': 'multiple_choice',
    'difficulty': 'easy',
    'options': ['2', '3', '4', '5']
})
```

### Get Questions
```python
# All questions for a session
questions = question_repo.get_session_questions(session_id)

# Unanswered questions
unanswered = question_repo.get_unanswered_questions(session_id)
```

### Answer Question
```python
# Record answer
answered = question_repo.answer_question(
    question_id,
    user_answer='4',
    time_taken=15  # seconds
)

# Check if correct
if answered.is_correct:
    print("Correct!")
```

### Question Statistics
```python
stats = question_repo.get_question_statistics(session_id)
# Returns: total, answered, correct, accuracy, avg_time, by_difficulty, by_type
```

---

## Interaction Repository

### Track Interaction
```python
interaction_repo = InteractionRepository(db)

interaction = interaction_repo.track_interaction(
    user_id,
    interaction_type='click',
    interaction_data={'button': 'submit', 'page': 'quiz'},
    session_id='session_123',
    page='quiz_page'
)
```

### Get Interactions
```python
# All user interactions
interactions = interaction_repo.get_user_interactions(user_id, limit=100)

# By type
clicks = interaction_repo.get_interactions_by_type(user_id, 'click')

# Recent (last 24 hours)
recent = interaction_repo.get_recent_interactions(user_id, hours=24)
```

### Interaction Summary
```python
summary = interaction_repo.get_interaction_summary(user_id)
# Returns: total, by_type, by_page, recent_activity, first/last interaction
```

### Cleanup
```python
# Delete old interactions
deleted = interaction_repo.delete_old_interactions(user_id, days=90)
```

---

## Best Practices

### 1. Always Use Context Managers or Dependency Injection
```python
# Good - FastAPI with dependency injection
@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user_repo = UserRepository(db)
    return user_repo.get(user_id)

# Good - Script with context manager
from contextlib import contextmanager

@contextmanager
def get_repository(repo_class):
    db = SessionLocal()
    try:
        yield repo_class(db)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# Usage
with get_repository(UserRepository) as user_repo:
    user = user_repo.get(user_id)
```

### 2. Handle Errors Gracefully
```python
try:
    user = user_repo.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
except Exception as e:
    logger.error(f"Error getting user: {e}")
    raise HTTPException(status_code=500, detail="Internal server error")
```

### 3. Use Eager Loading for Related Data
```python
# Bad - N+1 query problem
user = user_repo.get(user_id)
analytics = user.analytics  # Separate query
sessions = user.sessions  # Separate query for each

# Good - Single query with eager loading
user = user_repo.get_with_analytics(user_id)
analytics = user.analytics  # Already loaded
```

### 4. Use Pagination for Large Result Sets
```python
# Bad - Load all records
all_users = user_repo.get_multi(limit=999999)

# Good - Paginate
page_1 = user_repo.get_multi(skip=0, limit=20)
page_2 = user_repo.get_multi(skip=20, limit=20)
```

### 5. Use Transactions for Multiple Operations
```python
try:
    # Create user
    user = user_repo.create(user_data)
    
    # Create analytics
    analytics_repo.create_for_user(user.id)
    
    # Commit transaction
    db.commit()
except Exception as e:
    # Rollback on error
    db.rollback()
    raise
```

### 6. Use Bulk Operations for Multiple Records
```python
# Bad - Multiple individual inserts
for user_data in users_list:
    user_repo.create(user_data)

# Good - Single bulk insert
user_repo.bulk_create(users_list)
```

### 7. Clean Up Old Data Regularly
```python
# Schedule cleanup tasks
def cleanup_old_data():
    db = SessionLocal()
    try:
        session_repo = SessionRepository(db)
        interaction_repo = InteractionRepository(db)
        
        # Delete old sessions (90+ days)
        session_repo.delete_old_sessions(user_id, days=90)
        
        # Delete old interactions (90+ days)
        interaction_repo.delete_old_interactions(user_id, days=90)
        
        db.commit()
    finally:
        db.close()
```

### 8. Use Type Hints and Schemas
```python
from typing import Optional, List
from src.database.schemas import UserCreate, UserUpdate

def create_user(user_data: UserCreate, db: Session) -> User:
    user_repo = UserRepository(db)
    return user_repo.create_user(user_data)
```

---

## Common Patterns

### Pattern 1: Get or Create
```python
user, created = user_repo.get_or_create(
    username='john_doe',
    defaults={
        'email': 'john@example.com',
        'hashed_password': 'hashed_pass'
    }
)

if created:
    print("New user created")
else:
    print("Existing user retrieved")
```

### Pattern 2: Update or Create
```python
user = user_repo.get_by_username('john_doe')
if user:
    user_repo.update(user.id, {'full_name': 'John Smith'})
else:
    user_repo.create({
        'username': 'john_doe',
        'email': 'john@example.com',
        'hashed_password': 'pass'
    })
```

### Pattern 3: Soft Delete
```python
# Deactivate instead of deleting
user_repo.deactivate_user(user_id)

# Later, can reactivate
user_repo.activate_user(user_id)
```

### Pattern 4: Batch Processing
```python
# Process in batches
batch_size = 100
skip = 0

while True:
    users = user_repo.get_multi(skip=skip, limit=batch_size)
    if not users:
        break
    
    for user in users:
        # Process user
        pass
    
    skip += batch_size
```

---

## Performance Tips

1. **Use eager loading** for related data to avoid N+1 queries
2. **Paginate** large result sets
3. **Use bulk operations** for multiple records
4. **Index** frequently queried fields
5. **Cache** frequently accessed data
6. **Use connection pooling** (already configured)
7. **Limit** the number of returned fields when possible
8. **Use exists()** instead of get() when you only need to check existence

---

## Troubleshooting

### Issue: "No such table" error
**Solution**: Run Alembic migrations
```bash
alembic upgrade head
```

### Issue: "Object is not bound to a Session"
**Solution**: Refresh the object or use within the same session
```python
db.refresh(user)
# or
user = user_repo.get(user_id)  # Re-fetch
```

### Issue: "Transaction already committed"
**Solution**: Don't commit manually when using repositories
```python
# Let the repository handle commits
user = user_repo.create(user_data)  # Commits automatically
```

### Issue: Slow queries
**Solution**: Use eager loading and check for N+1 queries
```python
# Enable SQL logging to see queries
from src.database.config import settings
settings.DATABASE_ECHO = True
```

---

## Additional Resources

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [FastAPI Database Guide](https://fastapi.tiangolo.com/tutorial/sql-databases/)
- [Repository Pattern](https://martinfowler.com/eaaCatalog/repository.html)
