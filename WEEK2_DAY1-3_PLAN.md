# Week 2, Day 1-3: Database Integration Plan

**Goal:** Implement complete database layer with PostgreSQL/SQLAlchemy for data persistence

**Timeline:** 3 days  
**Status:** 🚀 Starting Now

---

## 📋 Overview

### Objectives
1. ✅ Set up PostgreSQL database
2. ✅ Create SQLAlchemy models
3. ✅ Implement data access layer (CRUD operations)
4. ✅ Set up Alembic migrations
5. ✅ Integrate database with existing API
6. ✅ Add database tests
7. ✅ Update documentation

### Why Database Integration?
- **Data Persistence:** Store user data, sessions, and analytics permanently
- **Scalability:** Handle multiple users and large datasets
- **Reliability:** Ensure data integrity and consistency
- **Performance:** Optimize queries and caching
- **Production Ready:** Essential for real-world deployment

---

## 🗓️ Day-by-Day Breakdown

### **Day 1: Database Setup & Models**

#### Morning (2-3 hours)
1. **Install Dependencies**
   ```bash
   pip install sqlalchemy psycopg2-binary alembic python-dotenv
   ```

2. **Create Database Configuration**
   - Database connection settings
   - Environment variables
   - Connection pooling

3. **Design Database Schema**
   - Users table
   - Study sessions table
   - Analytics table
   - Content table
   - Questions table

#### Afternoon (2-3 hours)
4. **Create SQLAlchemy Models**
   - User model
   - StudySession model
   - UserAnalytics model
   - Content model
   - Question model
   - Relationships and constraints

5. **Setup Database Connection**
   - Database engine
   - Session management
   - Connection pooling

**Deliverables:**
- ✅ `src/database/config.py`
- ✅ `src/database/models.py`
- ✅ `src/database/database.py`
- ✅ `.env.example`

---

### **Day 2: CRUD Operations & Migrations**

#### Morning (2-3 hours)
1. **Implement CRUD Operations**
   - User CRUD
   - Session CRUD
   - Analytics CRUD
   - Content CRUD
   - Question CRUD

2. **Create Repository Pattern**
   - Base repository
   - Specific repositories
   - Transaction management

#### Afternoon (2-3 hours)
3. **Setup Alembic Migrations**
   ```bash
   alembic init migrations
   ```
   - Initial migration
   - Migration scripts
   - Upgrade/downgrade functions

4. **Database Utilities**
   - Seed data scripts
   - Backup utilities
   - Reset scripts

**Deliverables:**
- ✅ `src/database/crud.py`
- ✅ `src/database/repositories/`
- ✅ `migrations/` (Alembic)
- ✅ `scripts/seed_database.py`

---

### **Day 3: API Integration & Testing**

#### Morning (2-3 hours)
1. **Integrate Database with API**
   - Update existing endpoints
   - Add database dependencies
   - Implement data persistence
   - Update response models

2. **Add New Database Endpoints**
   - User management endpoints
   - Session history endpoints
   - Analytics retrieval endpoints

#### Afternoon (2-3 hours)
3. **Database Testing**
   - Unit tests for models
   - Integration tests for CRUD
   - API tests with database
   - Migration tests

4. **Documentation**
   - Database schema documentation
   - API updates
   - Setup instructions

**Deliverables:**
- ✅ Updated `src/main.py`
- ✅ `tests/test_database.py`
- ✅ `tests/test_crud.py`
- ✅ `DATABASE_DOCUMENTATION.md`

---

## 🗄️ Database Schema Design

### **Users Table**
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    hashed_password VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### **Study Sessions Table**
```sql
CREATE TABLE study_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    session_id VARCHAR(255) UNIQUE NOT NULL,
    content_text TEXT,
    summary TEXT,
    questions JSONB,
    duration_minutes INTEGER,
    topics_covered TEXT[],
    difficulty_level VARCHAR(50),
    performance_score FLOAT,
    session_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);
```

### **User Analytics Table**
```sql
CREATE TABLE user_analytics (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    total_sessions INTEGER DEFAULT 0,
    total_study_hours FLOAT DEFAULT 0,
    average_accuracy FLOAT DEFAULT 0,
    topics_mastered TEXT[],
    weak_areas TEXT[],
    learning_velocity FLOAT DEFAULT 1.0,
    consistency_score FLOAT DEFAULT 0,
    metrics JSONB,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### **Content Table**
```sql
CREATE TABLE content (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500),
    content_type VARCHAR(50), -- 'text', 'pdf', 'video', etc.
    content_text TEXT,
    content_url VARCHAR(1000),
    metadata JSONB,
    tags TEXT[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### **Questions Table**
```sql
CREATE TABLE questions (
    id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES study_sessions(id) ON DELETE CASCADE,
    question_text TEXT NOT NULL,
    question_type VARCHAR(50), -- 'multiple_choice', 'short_answer', etc.
    difficulty VARCHAR(50),
    correct_answer TEXT,
    user_answer TEXT,
    is_correct BOOLEAN,
    time_taken_seconds INTEGER,
    confidence_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### **Interactions Table**
```sql
CREATE TABLE user_interactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    interaction_type VARCHAR(100), -- 'question_answered', 'content_viewed', etc.
    interaction_data JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 📁 File Structure

```
src/
├── database/
│   ├── __init__.py
│   ├── config.py           # Database configuration
│   ├── database.py         # Database connection & session
│   ├── models.py           # SQLAlchemy models
│   ├── crud.py             # CRUD operations
│   ├── repositories/       # Repository pattern
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── user_repository.py
│   │   ├── session_repository.py
│   │   └── analytics_repository.py
│   └── schemas.py          # Pydantic schemas for validation
│
├── migrations/             # Alembic migrations
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
│
└── scripts/
    ├── init_database.py    # Initialize database
    ├── seed_database.py    # Seed with sample data
    └── reset_database.py   # Reset database
```

---

## 🔧 Implementation Details

### **1. Database Configuration**

```python
# src/database/config.py
from pydantic_settings import BaseSettings

class DatabaseSettings(BaseSettings):
    DATABASE_URL: str = "postgresql://user:password@localhost/edumentor"
    DATABASE_ECHO: bool = False
    DATABASE_POOL_SIZE: int = 5
    DATABASE_MAX_OVERFLOW: int = 10
    
    class Config:
        env_file = ".env"
```

### **2. Database Connection**

```python
# src/database/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### **3. SQLAlchemy Models**

```python
# src/database/models.py
from sqlalchemy import Column, Integer, String, Boolean, Float, TIMESTAMP, ForeignKey, ARRAY, JSON
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    # ... more fields
    
    # Relationships
    sessions = relationship("StudySession", back_populates="user")
    analytics = relationship("UserAnalytics", back_populates="user")
```

### **4. CRUD Operations**

```python
# src/database/crud.py
from sqlalchemy.orm import Session
from . import models, schemas

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()
```

---

## 🧪 Testing Strategy

### **Unit Tests**
- Test model creation
- Test model relationships
- Test model constraints

### **Integration Tests**
- Test CRUD operations
- Test transactions
- Test cascading deletes

### **API Tests**
- Test endpoints with database
- Test data persistence
- Test error handling

---

## ✅ Success Criteria

### **Day 1 Complete When:**
- ✅ Database models created
- ✅ Database connection working
- ✅ Schema designed and documented

### **Day 2 Complete When:**
- ✅ CRUD operations implemented
- ✅ Migrations setup and working
- ✅ Repository pattern implemented

### **Day 3 Complete When:**
- ✅ API integrated with database
- ✅ All tests passing
- ✅ Documentation complete

---

## 🚀 Getting Started

### **Step 1: Install PostgreSQL**

**Windows:**
```bash
# Download from: https://www.postgresql.org/download/windows/
# Or use Docker:
docker run --name edumentor-postgres -e POSTGRES_PASSWORD=password -p 5432:5432 -d postgres:14
```

**Linux:**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
```

**macOS:**
```bash
brew install postgresql@14
brew services start postgresql@14
```

### **Step 2: Create Database**

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE edumentor;

# Create user
CREATE USER edumentor_user WITH PASSWORD 'your_password';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE edumentor TO edumentor_user;
```

### **Step 3: Install Python Dependencies**

```bash
pip install sqlalchemy psycopg2-binary alembic python-dotenv
```

### **Step 4: Create .env File**

```bash
# .env
DATABASE_URL=postgresql://edumentor_user:your_password@localhost/edumentor
DATABASE_ECHO=False
```

---

## 📊 Progress Tracking

### **Day 1 Tasks:**
- [ ] Install dependencies
- [ ] Setup database configuration
- [ ] Create database models
- [ ] Setup database connection
- [ ] Test connection

### **Day 2 Tasks:**
- [ ] Implement CRUD operations
- [ ] Create repository pattern
- [ ] Setup Alembic migrations
- [ ] Create initial migration
- [ ] Test migrations

### **Day 3 Tasks:**
- [ ] Integrate with API endpoints
- [ ] Add new database endpoints
- [ ] Write database tests
- [ ] Update documentation
- [ ] Verify everything works

---

## 🎯 Expected Outcomes

After completing Day 1-3, you will have:

1. ✅ **Fully Functional Database Layer**
   - PostgreSQL database running
   - SQLAlchemy models defined
   - CRUD operations working

2. ✅ **Data Persistence**
   - User data stored permanently
   - Session history tracked
   - Analytics calculated and stored

3. ✅ **Migration System**
   - Alembic configured
   - Initial migration created
   - Easy schema updates

4. ✅ **API Integration**
   - Endpoints using database
   - Data persisted across requests
   - Proper error handling

5. ✅ **Testing & Documentation**
   - Database tests passing
   - Schema documented
   - Setup instructions clear

---

## 💡 Pro Tips

1. **Use Docker for PostgreSQL** - Easier setup and consistent environment
2. **Test migrations early** - Catch schema issues before production
3. **Use transactions** - Ensure data consistency
4. **Index frequently queried fields** - Improve performance
5. **Document schema changes** - Keep team informed

---

## 🔄 Next Steps After Day 1-3

After completing database integration, we'll move to:

**Week 2, Day 4-5: Authentication System**
- JWT token implementation
- User registration/login
- Password hashing
- Protected endpoints

---

**Ready to start? Let's begin with Day 1! 🚀**

**Status:** 📝 Planning Complete - Ready for Implementation
