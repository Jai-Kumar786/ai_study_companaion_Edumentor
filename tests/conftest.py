"""
Pytest configuration and fixtures for repository tests
"""

import pytest
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database.models import Base

# Use PostgreSQL for testing (same as production)
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://edumentor_user:edumentor_pass@localhost:5432/edumentor"
)


@pytest.fixture(scope="function")
def db_session():
    """
    Create a fresh database session for each test.
    Uses PostgreSQL to support ARRAY types and other PostgreSQL-specific features.
    """
    engine = create_engine(TEST_DATABASE_URL, echo=False)
    
    # Create all tables (will skip if they exist)
    Base.metadata.create_all(engine)
    
    # Create session
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    yield session
    
    # Cleanup: rollback any uncommitted changes and close
    session.rollback()
    session.close()
    
    # Clean up test data (delete all records but keep tables)
    with engine.connect() as conn:
        # Delete in correct order to respect foreign keys
        conn.execute(Base.metadata.tables['questions'].delete())
        conn.execute(Base.metadata.tables['user_interactions'].delete())
        conn.execute(Base.metadata.tables['study_sessions'].delete())
        conn.execute(Base.metadata.tables['content'].delete())
        conn.execute(Base.metadata.tables['user_analytics'].delete())
        conn.execute(Base.metadata.tables['users'].delete())
        conn.commit()
