# AI Study Companion - Developer Guide

Complete technical documentation for developers working on the Edumentor platform.

---

## 📚 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Project Structure](#project-structure)
3. [Setup & Installation](#setup--installation)
4. [Core Components](#core-components)
5. [API Reference](#api-reference)
6. [Database Schema](#database-schema)
7. [AI Models](#ai-models)
8. [Frontend Development](#frontend-development)
9. [Testing](#testing)
10. [Deployment](#deployment)
11. [Contributing](#contributing)
12. [Troubleshooting](#troubleshooting)

---

## 🏗️ Architecture Overview

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend Layer                       │
│              (Streamlit Multi-Page App)                  │
│  ┌──────────┬──────────┬──────────┬──────────────────┐ │
│  │  Study   │   Chat   │ Progress │    Analytics     │ │
│  │ Session  │   Page   │Dashboard │       Lab        │ │
│  └──────────┴──────────┴──────────┴──────────────────┘ │
└─────────────────────────────────────────────────────────┘
                           │
                    HTTP/REST API
                           │
┌─────────────────────────────────────────────────────────┐
│                    Backend Layer                         │
│                  (FastAPI Application)                   │
│  ┌──────────────────────────────────────────────────┐  │
│  │              API Endpoints                        │  │
│  │  /summarize  /generate-questions  /chat          │  │
│  │  /recommendations  /analytics  /track-interaction│  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │                         │
┌─────────────────────────┐  ┌──────────────────────────┐
│     AI/ML Layer         │  │    Data Layer            │
│                         │  │                          │
│  ┌──────────────────┐  │  │  ┌────────────────────┐ │
│  │ Summarization    │  │  │  │  User Profiles     │ │
│  │ (BART/T5)        │  │  │  │  Sessions          │ │
│  ├──────────────────┤  │  │  │  Analytics         │ │
│  │ Question Gen     │  │  │  │  Recommendations   │ │
│  │ (T5)             │  │  │  └────────────────────┘ │
│  ├──────────────────┤  │  │                          │
│  │ Chatbot          │  │  │  (In-Memory / Database)  │
│  │ (DistilBERT)     │  │  │                          │
│  ├──────────────────┤  │  └──────────────────────────┘
│  │ Recommendations  │  │
│  │ (SVD/TF-IDF)     │  │
│  ├──────────────────┤  │
│  │ Analytics        │  │
│  │ (NumPy/Pandas)   │  │
│  └──────────────────┘  │
└─────────────────────────┘
```

### Technology Stack

**Backend:**
- FastAPI 0.101.0 - Modern web framework
- Pydantic 2.8.2 - Data validation
- Python 3.9+ - Core language

**AI/ML:**
- Transformers 4.44.1 - HuggingFace models
- PyTorch 2.7.1 - Deep learning framework
- Sentence-Transformers - Text embeddings
- Scikit-learn - ML algorithms

**Frontend:**
- Streamlit 1.37.1 - Web interface
- Plotly - Interactive visualizations
- Pandas - Data manipulation

**Data Processing:**
- NumPy - Numerical computing
- Pandas - Data analysis
- SQLAlchemy - ORM (future)

---

## 📁 Project Structure

```
ai_study_companion_Edumentor/
│
├── src/                          # Source code
│   ├── __init__.py
│   ├── main.py                   # FastAPI application entry point
│   │
│   ├── analytics/                # Learning analytics module
│   │   ├── __init__.py
│   │   └── learning_analytics.py # Analytics engine
│   │
│   ├── chatbot/                  # Conversational AI module
│   │   ├── __init__.py
│   │   └── conversation_manager.py # Chat logic
│   │
│   ├── frontend/                 # Streamlit UI
│   │   ├── __init__.py
│   │   └── app.py               # Multi-page interface
│   │
│   ├── question_generation/      # Question generation module
│   │   ├── __init__.py
│   │   └── generator.py         # T5-based generator
│   │
│   ├── recommendations/          # Recommendation engine
│   │   ├── __init__.py
│   │   └── engine.py            # Collaborative & content-based
│   │
│   ├── session/                  # Session management
│   │   ├── __init__.py
│   │   └── smart_session_manager.py # Adaptive sessions
│   │
│   └── summarization/            # Text summarization
│       ├── __init__.py
│       └── summarization.py     # BART/extractive methods
│
├── tests/                        # Test suite (to be created)
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_models.py
│   └── test_integration.py
│
├── docs/                         # Documentation
│   ├── USER_GUIDE.md
│   ├── DEVELOPER_GUIDE.md
│   └── API_DOCUMENTATION.md
│
├── scripts/                      # Utility scripts
│   ├── setup.sh
│   └── deploy.sh
│
├── .github/                      # GitHub workflows
│   └── workflows/
│       └── ci.yml
│
├── requirements.txt              # Python dependencies
├── README.md                     # Project overview
├── .gitignore                    # Git ignore rules
└── docker-compose.yml            # Docker configuration (to be created)
```

---

## 🚀 Setup & Installation

### Development Environment Setup

#### 1. Prerequisites

```bash
# Check Python version (3.9+ required)
python --version

# Check pip
pip --version

# Install virtualenv (if not installed)
pip install virtualenv
```

#### 2. Clone and Setup

```bash
# Clone repository
git clone https://github.com/yourusername/ai_study_companion_Edumentor.git
cd ai_study_companion_Edumentor

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 3. Environment Variables

Create `.env` file:

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# Model Configuration
MODEL_CACHE_DIR=~/.cache/huggingface/
USE_GPU=False

# Database (future)
DATABASE_URL=postgresql://user:password@localhost/edumentor

# Security (future)
SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

#### 4. Run Development Servers

```bash
# Terminal 1: Backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Frontend
streamlit run src/frontend/app.py --server.port 8501
```

### IDE Setup

#### VS Code Configuration

`.vscode/settings.json`:
```json
{
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.formatting.provider": "black",
  "python.testing.pytestEnabled": true,
  "python.testing.unittestEnabled": false,
  "editor.formatOnSave": true,
  "files.exclude": {
    "**/__pycache__": true,
    "**/*.pyc": true
  }
}
```

#### PyCharm Configuration

1. Set Python interpreter to virtual environment
2. Enable pytest as test runner
3. Configure Black as code formatter
4. Enable type checking with mypy

---

## 🔧 Core Components

### 1. Text Summarization (`src/summarization/summarization.py`)

#### Architecture

```python
class TextSummarizer:
    """
    Handles both extractive and abstractive summarization
    
    Models Used:
    - Extractive: Sentence ranking algorithm
    - Abstractive: DistilBART (sshleifer/distilbart-cnn-12-6)
    """
    
    def __init__(self):
        self.summarizer = pipeline(
            "summarization",
            model="sshleifer/distilbart-cnn-12-6"
        )
    
    def extractive_summary(self, text: str, max_length: int) -> Dict
    def abstractive_summary(self, text: str, max_length: int) -> Dict
```

#### Usage Example

```python
from src.summarization.summarization import TextSummarizer

summarizer = TextSummarizer()

# Extractive summarization
result = summarizer.extractive_summary(
    text="Your long text here...",
    max_length=130
)

# Abstractive summarization
result = summarizer.abstractive_summary(
    text="Your long text here...",
    max_length=130
)

print(result['summary'])
print(result['method'])
print(result['confidence'])
```

#### Customization

```python
# Use different model
from transformers import pipeline

custom_summarizer = pipeline(
    "summarization",
    model="facebook/bart-large-cnn"  # Larger, more accurate
)

# Fine-tune for specific domain
from transformers import BartForConditionalGeneration, BartTokenizer

model = BartForConditionalGeneration.from_pretrained("facebook/bart-base")
tokenizer = BartTokenizer.from_pretrained("facebook/bart-base")

# Train on your data
# ... training code ...
```

---

### 2. Question Generation (`src/question_generation/generator.py`)

#### Architecture

```python
class QuestionGenerator:
    """
    Generates questions using T5 model
    
    Model: t5-small (can upgrade to t5-base/t5-large)
    Question Types: factual, analytical, yes_no, open_ended
    """
    
    def __init__(self):
        self.tokenizer = T5Tokenizer.from_pretrained("t5-small")
        self.model = T5ForConditionalGeneration.from_pretrained("t5-small")
    
    def generate_questions(self, text: str, num_questions: int) -> List[Dict]
    def _classify_question_type(self, question: str) -> str
```

#### Usage Example

```python
from src.question_generation.generator import QuestionGenerator

generator = QuestionGenerator()

questions = generator.generate_questions(
    text="Machine learning is a subset of AI...",
    num_questions=5
)

for q in questions:
    print(f"Q: {q['question']}")
    print(f"Type: {q['type']}")
    print(f"Difficulty: {q['difficulty']}")
```

#### Advanced Features

```python
# Custom question templates
QUESTION_TEMPLATES = {
    'factual': [
        "What is {concept}?",
        "Define {term}.",
        "Who discovered {discovery}?"
    ],
    'analytical': [
        "How does {process} work?",
        "Why is {concept} important?",
        "Explain the relationship between {A} and {B}."
    ]
}

# Difficulty adjustment
def adjust_difficulty(question: str, target_difficulty: str) -> str:
    if target_difficulty == 'easy':
        # Simplify language
        pass
    elif target_difficulty == 'hard':
        # Add complexity
        pass
    return question
```

---

### 3. Chatbot (`src/chatbot/conversation_manager.py`)

#### Architecture

```python
class ConversationMemory:
    """Manages conversation history with embeddings"""
    def __init__(self, max_history: int = 10)
    def add_exchange(self, user_input, ai_response, context)
    def get_relevant_context(self, current_input, max_context=3)

class IntelligentChatbot:
    """Main chatbot with multiple response strategies"""
    def __init__(self)
    def generate_response(self, user_input, study_context) -> Dict
    def _determine_strategy(self, user_input) -> str
    def _handle_factual_question(self, question, context) -> Dict
    def _handle_clarification(self, question, history) -> Dict
    def _handle_study_guidance(self, question, context) -> Dict
```

#### Usage Example

```python
from src.chatbot.conversation_manager import IntelligentChatbot

chatbot = IntelligentChatbot()

# Simple question
response = chatbot.generate_response(
    user_input="What is machine learning?",
    study_context="Machine learning is a method of data analysis..."
)

print(response['answer'])
print(response['confidence'])
print(response['strategy'])
```

#### Extending the Chatbot

```python
# Add new response strategy
def _handle_code_explanation(self, question: str, context: str) -> Dict:
    """Handle programming-related questions"""
    # Extract code from context
    # Explain code functionality
    # Provide examples
    return {
        'answer': explanation,
        'confidence': 0.85,
        'strategy': 'code_explanation',
        'sources': ['Code analysis']
    }

# Register strategy
STRATEGY_HANDLERS = {
    'factual_qa': _handle_factual_question,
    'clarification': _handle_clarification,
    'study_guidance': _handle_study_guidance,
    'code_explanation': _handle_code_explanation  # New
}
```

---

### 4. Recommendation Engine (`src/recommendations/engine.py`)

#### Architecture

```python
class StudyRecommendationEngine:
    """
    Hybrid recommendation system
    
    Methods:
    - Collaborative Filtering (SVD-based)
    - Content-Based Filtering (TF-IDF + Cosine Similarity)
    - Hybrid (Weighted combination)
    """
    
    def __init__(self)
    def update_user_profile(self, user_id, interactions)
    def collaborative_filtering_recommendations(self, user_id, n=5)
    def content_based_recommendations(self, user_id, n=5)
    def hybrid_recommendations(self, user_id, n=10)
    def generate_learning_path(self, user_id, target_topics)
```

#### Usage Example

```python
from src.recommendations.engine import StudyRecommendationEngine

engine = StudyRecommendationEngine()

# Update user profile
engine.update_user_profile(
    user_id="user123",
    interactions={
        'topics_engaged': ['machine_learning', 'python'],
        'accuracy': 0.85,
        'session_duration': 45
    }
)

# Get recommendations
recommendations = engine.hybrid_recommendations(
    user_id="user123",
    n_recommendations=5
)

for rec in recommendations:
    print(f"Content: {rec['content_id']}")
    print(f"Score: {rec['hybrid_score']}")
```

#### Algorithm Details

**Collaborative Filtering:**
```python
# Uses Singular Value Decomposition (SVD)
from sklearn.decomposition import TruncatedSVD

# Create user-item interaction matrix
interaction_matrix = create_interaction_matrix(user_interactions)

# Apply SVD
svd = TruncatedSVD(n_components=50)
user_factors = svd.fit_transform(interaction_matrix)

# Predict ratings
predicted_ratings = np.dot(user_factors, svd.components_)
```

**Content-Based Filtering:**
```python
# Uses TF-IDF and Cosine Similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Vectorize content
vectorizer = TfidfVectorizer(max_features=1000)
content_vectors = vectorizer.fit_transform(content_texts)

# Calculate similarity
similarity_matrix = cosine_similarity(content_vectors)
```

---

### 5. Learning Analytics (`src/analytics/learning_analytics.py`)

#### Architecture

```python
class LearningAnalyticsEngine:
    """
    Comprehensive analytics for learning patterns
    
    Features:
    - Session tracking
    - Performance analysis
    - Progress trends
    - Knowledge gap detection
    - Study pattern analysis
    """
    
    def __init__(self)
    def track_study_session(self, user_id, session_data)
    def track_question_interaction(self, user_id, question_data)
    def generate_learning_insights(self, user_id) -> Dict
    def create_progress_visualization(self, user_id) -> Dict
```

#### Usage Example

```python
from src.analytics.learning_analytics import LearningAnalyticsEngine

analytics = LearningAnalyticsEngine()

# Track session
session_id = analytics.track_study_session(
    user_id="user123",
    session_data={
        'duration_minutes': 45,
        'questions_attempted': 10,
        'questions_correct': 8,
        'topics_covered': ['ML', 'Python']
    }
)

# Get insights
insights = analytics.generate_learning_insights("user123")

print(insights['summary_stats'])
print(insights['learning_progress'])
print(insights['recommendations'])
```

#### Metrics Calculated

```python
# Summary Statistics
- total_sessions: int
- total_study_time_hours: float
- average_session_length: float
- overall_accuracy: float
- study_streak_days: int
- learning_consistency: float (0-1)

# Learning Progress
- improvement_rate: float
- current_accuracy: float
- trend: str ('improving', 'stable', 'declining')
- consistency_score: float (0-1)

# Strengths & Weaknesses
- strengths: Dict[str, List[str]]
- weaknesses: Dict[str, List[str]]
- topic_performance: Dict[str, float]
```

---

## 🌐 API Reference

### Base URL
```
http://localhost:8000
```

### Authentication
Currently no authentication. JWT auth coming in Week 2.

### Endpoints

#### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "3.0.0",
  "features_available": {
    "summarization": true,
    "question_generation": true,
    "conversation": true,
    "recommendations": true,
    "analytics": true
  }
}
```

#### 2. Summarize Text
```http
POST /summarize
Content-Type: application/json

{
  "text": "Your text here...",
  "max_length": 130
}
```

**Response:**
```json
{
  "summary": "Condensed text...",
  "method": "transformer-abstractive",
  "confidence": 0.9
}
```

#### 3. Generate Questions
```http
POST /generate-questions
Content-Type: application/json

{
  "text": "Your text here...",
  "num_questions": 5
}
```

**Response:**
```json
{
  "questions": [
    {
      "question": "What is...?",
      "type": "factual",
      "difficulty": "medium",
      "confidence": 0.8
    }
  ]
}
```

#### 4. Chat with AI
```http
POST /chat
Content-Type: application/json

{
  "question": "Explain machine learning",
  "context": "Machine learning is..."
}
```

**Response:**
```json
{
  "answer": "Machine learning is...",
  "confidence": 0.85,
  "sources": ["Study context analysis"]
}
```

#### 5. Track Interaction
```http
POST /track-interaction
Content-Type: application/json

{
  "user_id": "user123",
  "session_data": {
    "topics_engaged": ["ML"],
    "accuracy": 0.85
  }
}
```

#### 6. Get Recommendations
```http
POST /recommendations
Content-Type: application/json

{
  "user_id": "user123",
  "recommendation_type": "hybrid",
  "n_recommendations": 5
}
```

#### 7. Get Analytics
```http
POST /analytics
Content-Type: application/json

"user123"
```

### Error Handling

All endpoints return standard HTTP status codes:

- `200 OK`: Success
- `400 Bad Request`: Invalid input
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error response format:
```json
{
  "detail": "Error message here"
}
```

---

## 🗄️ Database Schema

### Future Database Design (PostgreSQL)

```sql
-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    preferences JSONB DEFAULT '{}'::jsonb,
    is_active BOOLEAN DEFAULT true
);

-- Study sessions table
CREATE TABLE study_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    session_type VARCHAR(50),
    duration_minutes INTEGER,
    content_studied TEXT,
    questions_attempted INTEGER DEFAULT 0,
    questions_correct INTEGER DEFAULT 0,
    topics_covered TEXT[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_data JSONB DEFAULT '{}'::jsonb
);

-- User analytics table
CREATE TABLE user_analytics (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    metric_type VARCHAR(100),
    metric_value FLOAT,
    metadata JSONB DEFAULT '{}'::jsonb,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Content library table
CREATE TABLE content_library (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content_type VARCHAR(50),
    content_text TEXT,
    topics TEXT[],
    difficulty_level VARCHAR(20),
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Recommendations table
CREATE TABLE recommendations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    content_id INTEGER REFERENCES content_library(id),
    recommendation_score FLOAT,
    recommendation_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    interacted BOOLEAN DEFAULT false
);

-- Conversation history table
CREATE TABLE conversation_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    user_message TEXT NOT NULL,
    ai_response TEXT NOT NULL,
    context TEXT,
    confidence FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_sessions_user_id ON study_sessions(user_id);
CREATE INDEX idx_sessions_created_at ON study_sessions(created_at);
CREATE INDEX idx_analytics_user_id ON user_analytics(user_id);
CREATE INDEX idx_recommendations_user_id ON recommendations(user_id);
CREATE INDEX idx_conversation_user_id ON conversation_history(user_id);
```

### SQLAlchemy Models (Future)

```python
from sqlalchemy import Column, Integer, String, Float, Boolean, TIMESTAMP, ARRAY, JSON
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(TIMESTAMP)
    preferences = Column(JSON)
    is_active = Column(Boolean, default=True)

class StudySession(Base):
    __tablename__ = 'study_sessions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    duration_minutes = Column(Integer)
    questions_attempted = Column(Integer)
    questions_correct = Column(Integer)
    topics_covered = Column(ARRAY(String))
    created_at = Column(TIMESTAMP)
    session_data = Column(JSON)
```

---

## 🤖 AI Models

### Model Configuration

```python
# config/models.py

MODEL_CONFIG = {
    'summarization': {
        'model_name': 'sshleifer/distilbart-cnn-12-6',
        'alternatives': [
            'facebook/bart-large-cnn',  # Better quality, slower
            't5-small',  # Faster, good quality
        ],
        'max_length': 512,
        'min_length': 30
    },
    'question_generation': {
        'model_name': 't5-small',
        'alternatives': [
            't5-base',  # Better quality
            't5-large',  # Best quality, slowest
        ],
        'max_questions': 10,
        'temperature': 0.7
    },
    'chatbot': {
        'qa_model': 'distilbert-base-cased-distilled-squad',
        'conversation_model': 't5-small',
        'embedding_model': 'all-MiniLM-L6-v2'
    }
}
```

### Model Loading

```python
# utils/model_loader.py

from transformers import pipeline
import torch

class ModelLoader:
    """Lazy loading and caching of AI models"""
    
    _models = {}
    
    @classmethod
    def get_model(cls, model_type: str, model_name: str):
        """Load model with caching"""
        cache_key = f"{model_type}_{model_name}"
        
        if cache_key not in cls._models:
            device = 0 if torch.cuda.is_available() else -1
            cls._models[cache_key] = pipeline(
                model_type,
                model=model_name,
                device=device
            )
        
        return cls._models[cache_key]
    
    @classmethod
    def clear_cache(cls):
        """Clear model cache to free memory"""
        cls._models.clear()
        torch.cuda.empty_cache() if torch.cuda.is_available() else None
```

### Fine-Tuning Models

```python
# scripts/fine_tune.py

from transformers import Trainer, TrainingArguments
from datasets import load_dataset

def fine_tune_summarization_model(
    base_model: str,
    dataset_path: str,
    output_dir: str
):
    """Fine-tune summarization model on custom data"""
    
    # Load dataset
    dataset = load_dataset('json', data_files=dataset_path)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=3,
        per_device_train_batch_size=4,
        save_steps=1000,
        save_total_limit=2,
        logging_steps=100
    )
    
    # Initialize trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=dataset['train'],
        eval_dataset=dataset['validation']
    )
    
    # Train
    trainer.train()
    
    # Save
    trainer.save_model(output_dir)
```

---

## 🎨 Frontend Development

### Streamlit Architecture

```python
# src/frontend/app.py structure

class AdvancedStudyCompanionUI:
    def __init__(self):
        self.api_base = "http://localhost:8000"
        self._initialize_session_state()
    
    def main(self):
        """Main entry point"""
        self._render_sidebar()
        self._route_to_page()
    
    def _render_sidebar(self):
        """Render navigation sidebar"""
        pass
    
    def study_session_page(self):
        """Study session interface"""
        pass
    
    def ai_tutor_chat_page(self):
        """Chat interface"""
        pass
    
    def progress_dashboard_page(self):
        """Analytics dashboard"""
        pass
```

### Custom Components

```python
# components/custom_widgets.py

import streamlit as st

def render_question_card(question: Dict, index: int):
    """Render a question card with answer input"""
    with st.expander(f"Question {index}: {question['type']}"):
        st.markdown(f"**Q{index}:** {question['question']}")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.caption(f"Type: {question['type']}")
        with col2:
            st.caption(f"Difficulty: {question['difficulty']}")
        with col3:
            st.caption(f"Confidence: {question['confidence']:.1%}")
        
        answer = st.text_area(f"Your answer:", key=f"answer_{index}")
        
        if st.button(f"Discuss with AI", key=f"discuss_{index}"):
            return answer
    
    return None

def render_progress_chart(data: pd.DataFrame):
    """Render interactive progress chart"""
    import plotly.express as px
    
    fig = px.line(
        data,
        x='date',
        y='accuracy',
        title='Learning Progress Over Time'
    )
    
    st.plotly_chart(fig, use_container_width=True)
```

### State Management

```python
# Session state management

def initialize_session_state():
    """Initialize all session state variables"""
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    
    if 'study_session_data' not in st.session_state:
        st.session_state.study_session_data = {
            'sessions': [],
            'total_questions': 0,
            'total_summaries': 0
        }
    
    if 'user_preferences' not in st.session_state:
        st.session_state.user_preferences = {
            'theme': 'light',
            'default_questions': 5,
            'default_summary_length': 130
        }
```

---

## 🧪 Testing

### Test Structure

```python
# tests/test_api.py

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_health_check():
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_summarize_endpoint():
