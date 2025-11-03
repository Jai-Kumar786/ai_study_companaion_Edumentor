"""
Enhanced AI Study Companion API with proper error handling, logging, and middleware
Version 2.0 - Production Ready
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
from datetime import datetime

# Import core utilities
from src.core import setup_logging, get_logger, register_exception_handlers
from src.middleware import RequestLoggingMiddleware, PerformanceMonitoringMiddleware

# Import database and cache
from src.database.database import get_db, init_db, check_db_connection
from src.cache.redis_client import redis_client, get_redis_client

# Import API routers
from src.api.routes import users, sessions, analytics, auth

# Setup logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "colored")  # 'json' for production
LOG_FILE = os.getenv("LOG_FILE", None)

setup_logging(log_level=LOG_LEVEL, log_format=LOG_FORMAT, log_file=LOG_FILE)
logger = get_logger(__name__)


# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown"""
    # Startup
    logger.info("Starting AI Study Companion API v2.0...")
    
    try:
        # Initialize database
        logger.info("Initializing database connection...")
        init_db()
        logger.info("Database initialized successfully")
        
        # Initialize Redis cache
        logger.info("Initializing Redis cache...")
        client = get_redis_client()
        if client:
            logger.info("Redis cache initialized successfully")
        else:
            logger.warning("Redis cache not available - running without caching")
        
        logger.info("Application startup complete")
        
    except Exception as e:
        logger.error(f"Failed to initialize application: {e}", exc_info=True)
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Study Companion API...")
    
    try:
        redis_client.close()
        logger.info("Redis connection closed")
        
        # Database connections are managed by SQLAlchemy pool
        logger.info("Database connections closed")
        
        logger.info("Application shutdown complete")
        
    except Exception as e:
        logger.error(f"Error during shutdown: {e}", exc_info=True)


# Create FastAPI application
app = FastAPI(
    title="AI Study Companion API",
    description="Advanced AI-powered educational platform with personalized learning",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Add custom middleware
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    PerformanceMonitoringMiddleware,
    slow_request_threshold_ms=float(os.getenv("SLOW_REQUEST_THRESHOLD_MS", "1000"))
)


# Register exception handlers
register_exception_handlers(app)


# Include API routers
app.include_router(auth.router, prefix="/api/v2")  # Authentication routes
app.include_router(users.router, prefix="/api/v2")
app.include_router(sessions.router, prefix="/api/v2")
app.include_router(analytics.router, prefix="/api/v2")


# Root endpoint
@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "AI Study Companion API",
        "version": "2.0.0",
        "status": "operational",
        "documentation": "/api/docs",
        "timestamp": datetime.utcnow().isoformat()
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """Comprehensive health check"""
    
    # Check database
    db_status = "healthy"
    try:
        db = next(get_db())
        db.execute("SELECT 1")
        db.close()
    except Exception as e:
        db_status = "unhealthy"
        logger.error(f"Database health check failed: {e}")
    
    # Check Redis
    cache_status = "healthy"
    try:
        redis_client = get_redis_client()
        if redis_client:
            redis_client.ping()
        else:
            cache_status = "unavailable"
    except Exception as e:
        cache_status = "unhealthy"
        logger.error(f"Redis health check failed: {e}")
    
    # Overall status
    overall_status = "healthy" if db_status == "healthy" else "degraded"
    
    return {
        "status": overall_status,
        "version": "2.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "components": {
            "api": "healthy",
            "database": db_status,
            "cache": cache_status,
            "ai_models": "available"
        },
        "features_available": {
            "user_management": True,
            "session_management": True,
            "analytics": True,
            "summarization": True,
            "question_generation": True,
            "conversation": True,
            "caching": cache_status == "healthy"
        }
    }


# Metrics endpoint
@app.get("/metrics")
async def get_metrics():
    """Get application metrics"""
    
    from src.cache.cache_service import cache_service
    
    cache_stats = cache_service.get_stats()
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "cache": cache_stats,
        "api": {
            "version": "2.0.0",
            "uptime_seconds": "N/A"  # Would need to track startup time
        }
    }


# Legacy endpoints compatibility (from old main.py)
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class TextInput(BaseModel):
    text: str
    max_length: int = 130
    num_questions: int = 5

class SummaryResponse(BaseModel):
    summary: str
    method: str
    confidence: float

class QuestionResponse(BaseModel):
    questions: List[Dict[str, Any]]

class ConversationInput(BaseModel):
    question: str
    context: str = ""

class ConversationResponse(BaseModel):
    answer: str
    confidence: float
    sources: List[str] = []


@app.post("/summarize", response_model=SummaryResponse, tags=["AI Features"])
async def summarize_text(input_data: TextInput):
    """Generate text summary (legacy endpoint)"""
    from src.summarization.summarization import advanced_summarization
    
    try:
        result = advanced_summarization(input_data.text, input_data.max_length)
        return SummaryResponse(
            summary=result["summary"],
            method=result["method"],
            confidence=result["confidence"]
        )
    except Exception as e:
        logger.error(f"Summarization failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")


@app.post("/generate-questions", response_model=QuestionResponse, tags=["AI Features"])
async def generate_questions(input_data: TextInput):
    """Generate study questions (legacy endpoint)"""
    from src.question_generation.generator import advanced_question_generation
    
    try:
        questions = advanced_question_generation(input_data.text, input_data.num_questions)
        return QuestionResponse(questions=questions)
    except Exception as e:
        logger.error(f"Question generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Question generation failed: {str(e)}")


@app.post("/chat", response_model=ConversationResponse, tags=["AI Features"])
async def chat_with_ai(input_data: ConversationInput):
    """Chat with AI tutor (legacy endpoint)"""
    from src.chatbot.conversation_manager import IntelligentChatbot
    
    try:
        chatbot = IntelligentChatbot()
        response = chatbot.generate_response(input_data.question, input_data.context)
        
        return ConversationResponse(
            answer=response["answer"],
            confidence=response["confidence"],
            sources=response.get("sources", [])
        )
    except Exception as e:
        logger.error(f"Chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    # Run with uvicorn
    uvicorn.run(
        "src.main_v2:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
