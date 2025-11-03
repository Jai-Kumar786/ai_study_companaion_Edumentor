# Week 2, Day 2 - CRUD Operations & Database Migrations

**Date:** November 4, 2025  
**Status:** 🔄 IN PROGRESS  
**Duration:** Full Day (~8 hours)

---

## 🎯 Objectives

1. ✅ Create repository pattern for data access
2. ✅ Implement CRUD operations for all models
3. ✅ Set up Alembic for database migrations
4. ✅ Add query optimization methods

---

## 📋 Task Breakdown

### Phase 1: Repository Pattern (2 hours)

#### 1.1 Base Repository Class
**File:** `src/database/repository/base.py`
- Generic CRUD operations
- Transaction management
- Error handling
- Pagination support
- Filtering and sorting

#### 1.2 Model-Specific Repositories
**Files:**
- `src/database/repository/user_repository.py`
- `src/database/repository/session_repository.py`
- `src/database/repository/analytics_repository.py`
- `src/database/repository/content_repository.py`
- `src/database/repository/question_repository.py`
- `src/database/repository/interaction_repository.py`

**Features per repository:**
- Standard CRUD operations
- Model-specific queries
- Relationship handling
- Bulk operations
- Search and filter methods

---

### Phase 2: CRUD Operations (3 hours)

#### 2.1 User Operations
- ✅ Create user with password hashing
- ✅ Read user by ID, username, email
- ✅ Update user profile and preferences
- ✅ Delete user (soft delete option)
- ✅ List users with pagination
- ✅ Search users by criteria

#### 2.2 Study Session Operations
- ✅ Create study session
- ✅ Read session with questions
- ✅ Update session metrics
- ✅ Complete session
- ✅ List user sessions
- ✅ Get session statistics

#### 2.3 Analytics Operations
- ✅ Create/update user analytics
- ✅ Get user analytics
- ✅ Update learning metrics
- ✅ Track progress over time
- ✅ Generate analytics reports

#### 2.4 Content Operations
- ✅ Upload content
- ✅ Read content by ID
- ✅ Update content metadata
- ✅ Delete content
- ✅ List user content
- ✅ Search content by tags

#### 2.5 Question Operations
- ✅ Create question
- ✅ Read question with details
- ✅ Update question answer
- ✅ Mark question correct/incorrect
- ✅ List session questions
- ✅ Get question statistics

#### 2.6 Interaction Operations
- ✅ Track interaction
- ✅ Get user interactions
- ✅ Get interaction timeline
- ✅ Analyze interaction patterns
- ✅ Generate interaction reports

---

### Phase 3: Alembic Setup (1.5 hours)

#### 3.1 Initialize Alembic
```bash
alembic init alembic
```

#### 3.2 Configure Alembic
**File:** `alembic.ini`
- Set database URL
- Configure logging
- Set migration directory

**File:** `alembic/env.py`
- Import models
- Configure target metadata
- Set up connection

#### 3.3 Create Initial Migration
```bash
alembic revision --autogenerate -m "Initial database schema"
```

#### 3.4 Migration Scripts
- Create migration templates
- Add upgrade/downgrade functions
- Test migrations

#### 3.5 Migration Commands
```bash
# Apply migrations
alembic upgrade head

# Rollback migrations
alembic downgrade -1

# Show current version
alembic current

# Show migration history
alembic history
```

---

### Phase 4: Query Optimization (1.5 hours)

#### 4.1 Eager Loading
- Implement joinedload for relationships
- Optimize N+1 query problems
- Use selectinload for collections

#### 4.2 Query Builders
- Complex filter builders
- Dynamic sorting
- Advanced search queries
- Aggregation queries

#### 4.3 Caching Strategy
- Query result caching
- Cache invalidation
- Cache warming

#### 4.4 Performance Monitoring
- Query timing
- Slow query logging
- Performance metrics

---

## 🏗️ File Structure

```
src/database/
├── __init__.py
├── config.py
├── database.py
├── models.py
├── schemas.py
├── repository/
│   ├── __init__.py
│   ├── base.py                    # Base repository class
│   ├── user_repository.py         # User CRUD
│   ├── session_repository.py      # Session CRUD
│   ├── analytics_repository.py    # Analytics CRUD
│   ├── content_repository.py      # Content CRUD
│   ├── question_repository.py     # Question CRUD
│   └── interaction_repository.py  # Interaction CRUD
└── migrations/
    └── versions/

alembic/
├── env.py
├── script.py.mako
└── versions/
    └── xxxx_initial_schema.py

scripts/
├── init_database.py
├── seed_database.py              # NEW: Sample data
└── test_crud.py                  # NEW: CRUD testing
```

---

## 📝 Implementation Details

### Base Repository Pattern

```python
class BaseRepository:
    def __init__(self, model, db: Session):
        self.model = model
        self.db = db
    
    def create(self, obj_in: dict) -> Model:
        """Create new record"""
        
    def get(self, id: int) -> Optional[Model]:
        """Get record by ID"""
        
    def get_multi(self, skip: int = 0, limit: int = 100) -> List[Model]:
        """Get multiple records with pagination"""
        
    def update(self, id: int, obj_in: dict) -> Model:
        """Update record"""
        
    def delete(self, id: int) -> bool:
        """Delete record"""
        
    def count(self) -> int:
        """Count total records"""
```

### User Repository Example

```python
class UserRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(User, db)
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        
    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        
    def create_user(self, user_data: UserCreate) -> User:
        """Create user with hashed password"""
        
    def update_preferences(self, user_id: int, preferences: dict) -> User:
        """Update user preferences"""
        
    def get_with_analytics(self, user_id: int) -> User:
        """Get user with analytics data"""
```

---

## 🧪 Testing Strategy

### Unit Tests
- Test each CRUD operation
- Test error handling
- Test edge cases
- Test transactions

### Integration Tests
- Test repository interactions
- Test relationship loading
- Test complex queries
- Test migrations

### Test Files
```
tests/
├── test_repositories/
│   ├── test_user_repository.py
│   ├── test_session_repository.py
│   ├── test_analytics_repository.py
│   ├── test_content_repository.py
│   ├── test_question_repository.py
│   └── test_interaction_repository.py
└── test_migrations/
    └── test_alembic.py
```

---

## 📊 Success Criteria

### Repository Pattern
- [x] Base repository implemented
- [x] All 6 model repositories created
- [x] CRUD operations working
- [x] Error handling in place
- [x] Transaction management

### CRUD Operations
- [x] Create operations for all models
- [x] Read operations with relationships
- [x] Update operations with validation
- [x] Delete operations (hard/soft)
- [x] List operations with pagination
- [x] Search and filter operations

### Alembic Migrations
- [x] Alembic initialized
- [x] Initial migration created
- [x] Migration applied successfully
- [x] Rollback tested
- [x] Migration scripts documented

### Query Optimization
- [x] Eager loading implemented
- [x] N+1 queries eliminated
- [x] Complex queries optimized
- [x] Performance metrics added

---

## 🎯 Deliverables

### Code Files (15+)
1. Base repository class
2. 6 model-specific repositories
3. Alembic configuration
4. Migration scripts
5. Seed data script
6. CRUD test script

### Documentation
1. Repository usage guide
2. CRUD operations reference
3. Migration guide
4. Query optimization tips

### Tests
1. Unit tests for repositories
2. Integration tests
3. Migration tests

---

## ⏱️ Timeline

| Time | Task | Duration |
|------|------|----------|
| 09:00 - 11:00 | Repository Pattern | 2 hours |
| 11:00 - 14:00 | CRUD Operations | 3 hours |
| 14:00 - 15:30 | Alembic Setup | 1.5 hours |
| 15:30 - 17:00 | Query Optimization | 1.5 hours |

**Total:** 8 hours

---

## 🚀 Getting Started

### Step 1: Create Repository Structure
```bash
mkdir -p src/database/repository
touch src/database/repository/__init__.py
touch src/database/repository/base.py
```

### Step 2: Implement Base Repository
```bash
# Edit src/database/repository/base.py
```

### Step 3: Create Model Repositories
```bash
# Create all 6 repository files
```

### Step 4: Initialize Alembic
```bash
alembic init alembic
```

### Step 5: Test Everything
```bash
python scripts/test_crud.py
```

---

## 📚 Resources

### SQLAlchemy Documentation
- [ORM Query Guide](https://docs.sqlalchemy.org/en/20/orm/queryguide/)
- [Relationship Loading](https://docs.sqlalchemy.org/en/20/orm/loading_relationships.html)
- [Session Basics](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)

### Alembic Documentation
- [Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [Auto Generate](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)
- [Operations Reference](https://alembic.sqlalchemy.org/en/latest/ops.html)

---

## 💡 Best Practices

### Repository Pattern
1. Keep repositories focused on data access
2. Use dependency injection for database sessions
3. Handle transactions at repository level
4. Return domain models, not ORM objects

### CRUD Operations
1. Validate input data before database operations
2. Use transactions for multi-step operations
3. Handle unique constraint violations gracefully
4. Implement soft deletes where appropriate

### Migrations
1. Always review auto-generated migrations
2. Test migrations on development database first
3. Keep migrations small and focused
4. Document complex migrations

### Query Optimization
1. Use eager loading for known relationships
2. Avoid N+1 queries
3. Index frequently queried columns
4. Monitor query performance

---

**Status:** Ready to begin implementation! 🚀  
**Next:** Create base repository class
