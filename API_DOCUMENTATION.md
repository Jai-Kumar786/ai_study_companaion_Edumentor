# AI Study Companion - API Documentation

Complete REST API reference for the Edumentor platform.

**Version:** 3.0.0  
**Base URL:** `http://localhost:8000`  
**Protocol:** HTTP/HTTPS

---

## 📚 Table of Contents

1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Core Endpoints](#core-endpoints)
4. [Analytics Endpoints](#analytics-endpoints)
5. [Error Handling](#error-handling)
6. [Rate Limiting](#rate-limiting)
7. [Examples](#examples)
8. [SDKs & Client Libraries](#sdks--client-libraries)

---

## 🌐 Overview

### API Design Principles

- **RESTful**: Follows REST architectural style
- **JSON**: All requests and responses use JSON
- **Stateless**: Each request contains all necessary information
- **Versioned**: API version in URL path (future)

### Base URL

```
Development: http://localhost:8000
Production: https://api.edumentor.ai/v1
```

### Content Type

All requests must include:
```http
Content-Type: application/json
```

### Response Format

Standard success response:
```json
{
  "status": "success",
  "data": { ... },
  "timestamp": "2025-01-15T10:30:00Z"
}
```

Standard error response:
```json
{
  "status": "error",
  "detail": "Error message",
  "code": "ERROR_CODE",
  "timestamp": "2025-01-15T10:30:00Z"
}
```

---

## 🔐 Authentication

### Current Status
**No authentication required** (development mode)

### Future Implementation (Week 2)

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!"
}
```

**Response:**
```json
{
  "user_id": "user_123",
  "username": "john_doe",
  "email": "john@example.com",
  "created_at": "2025-01-15T10:30:00Z"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "SecurePass123!"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Using JWT Token
```http
GET /protected-endpoint
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 🎯 Core Endpoints

### 1. Health Check

Check API status and availability.

```http
GET /health
```

**Response:** `200 OK`
```json
{
  "status": "healthy",
  "version": "3.0.0",
  "features_available": {
    "summarization": true,
    "question_generation": true,
    "conversation": true,
    "recommendations": true,
    "analytics": true,
    "user_tracking": true
  },
  "users_tracked": 42,
  "total_sessions": 156,
  "environment": "production-ready"
}
```

**cURL Example:**
```bash
curl -X GET http://localhost:8000/health
```

---

### 2. Text Summarization

Generate AI-powered summaries of text content.

```http
POST /summarize
Content-Type: application/json

{
  "text": "Your text content here...",
  "max_length": 130
}
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| text | string | Yes | Text to summarize (20-5000 chars) |
| max_length | integer | No | Maximum summary length (50-300, default: 130) |

**Response:** `200 OK`
```json
{
  "summary": "Condensed version of the text...",
  "method": "transformer-abstractive",
  "confidence": 0.92
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| summary | string | Generated summary text |
| method | string | Summarization method used |
| confidence | float | Confidence score (0-1) |

**Error Responses:**

- `400 Bad Request`: Invalid input (text too short/long)
- `500 Internal Server Error`: Summarization failed

**cURL Example:**
```bash
curl -X POST http://localhost:8000/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Artificial intelligence is transforming education...",
    "max_length": 130
  }'
```

**Python Example:**
```python
import requests

response = requests.post(
    "http://localhost:8000/summarize",
    json={
        "text": "Your text here...",
        "max_length": 130
    }
)

data = response.json()
print(data['summary'])
```

---

### 3. Question Generation

Generate intelligent questions from text content.

```http
POST /generate-questions
Content-Type: application/json

{
  "text": "Your text content here...",
  "num_questions": 5
}
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| text | string | Yes | Source text for questions |
| num_questions | integer | No | Number of questions (3-10, default: 5) |

**Response:** `200 OK`
```json
{
  "questions": [
    {
      "question": "What is the main topic discussed?",
      "type": "factual",
      "difficulty": "medium",
      "confidence": 0.85,
      "generation_method": "template-enhanced"
    },
    {
      "question": "How does this concept relate to broader topics?",
      "type": "analytical",
      "difficulty": "hard",
      "confidence": 0.78,
      "generation_method": "content-specific"
    }
  ]
}
```

**Question Types:**
- `factual`: What, who, where, when questions
- `analytical`: How, why questions
- `yes_no`: Yes/no questions
- `open_ended`: Open-ended discussion questions

**Difficulty Levels:**
- `easy`: Basic comprehension
- `medium`: Application and analysis
- `hard`: Synthesis and evaluation

**cURL Example:**
```bash
curl -X POST http://localhost:8000/generate-questions \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Machine learning is a subset of AI...",
    "num_questions": 5
  }'
```

---

### 4. AI Chat

Interact with the AI tutor for explanations and guidance.

```http
POST /chat
Content-Type: application/json

{
  "question": "Can you explain machine learning?",
  "context": "Machine learning is a method of data analysis..."
}
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| question | string | Yes | User's question |
| context | string | No | Study material context |

**Response:** `200 OK`
```json
{
  "answer": "Machine learning is a branch of artificial intelligence...",
  "confidence": 0.88,
  "sources": ["Study context analysis", "Educational best practices"]
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| answer | string | AI-generated response |
| confidence | float | Response confidence (0-1) |
| sources | array | Information sources used |

**cURL Example:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is supervised learning?",
    "context": "Machine learning includes supervised and unsupervised learning..."
  }'
```

---

## 📊 Analytics Endpoints

### 5. Track User Interaction

Track user study sessions for analytics and recommendations.

```http
POST /track-interaction
Content-Type: application/json

{
  "user_id": "user_123",
  "session_data": {
    "topics_engaged": ["machine_learning", "python"],
    "accuracy": 0.85,
    "session_duration": 45,
    "questions_attempted": 10,
    "questions_correct": 8
  },
  "question_data": {
    "question_id": "q_456",
    "correct": true,
    "time_to_answer": 30
  }
}
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| user_id | string | Yes | Unique user identifier |
| session_data | object | Yes | Session information |
| question_data | object | No | Question-level data |

**Session Data Fields:**

| Field | Type | Description |
|-------|------|-------------|
| topics_engaged | array | Topics studied |
| accuracy | float | Session accuracy (0-1) |
| session_duration | integer | Duration in minutes |
| questions_attempted | integer | Questions attempted |
| questions_correct | integer | Correct answers |

**Response:** `200 OK`
```json
{
  "status": "success",
  "message": "Interaction tracked successfully",
  "user_profile_updated": true
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/track-interaction \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "session_data": {
      "topics_engaged": ["AI", "ML"],
      "accuracy": 0.85,
      "session_duration": 45
    }
  }'
```

---

### 6. Get Recommendations

Get personalized content recommendations.

```http
POST /recommendations
Content-Type: application/json

{
  "user_id": "user_123",
  "recommendation_type": "hybrid",
  "n_recommendations": 5
}
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| recommendation_type | string | No | Type: "collaborative", "content_based", "hybrid" |
| n_recommendations | integer | No | Number of recommendations (1-20, default: 5) |

**Response:** `200 OK`
```json
{
  "user_id": "user_123",
  "recommendation_type": "hybrid",
  "recommendations": [
    {
      "content_id": "advanced_ml_1",
      "title": "Advanced Machine Learning",
      "score": 0.92,
      "recommendation_type": "based_on_interests"
    },
    {
      "content_id": "python_advanced_2",
      "title": "Advanced Python Programming",
      "score": 0.87,
      "recommendation_type": "collaborative_filtering"
    }
  ],
  "generated_at": "2025-01-15T10:30:00Z"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/recommendations \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "recommendation_type": "hybrid",
    "n_recommendations": 5
  }'
```

---

### 7. Get User Analytics

Retrieve comprehensive learning analytics for a user.

```http
POST /analytics
Content-Type: application/json

"user_123"
```

**Request Body:** User ID as string

**Response:** `200 OK`
```json
{
  "user_id": "user_123",
  "analytics": {
    "summary_stats": {
      "total_sessions": 15,
      "average_accuracy": 0.82,
      "favorite_topics": ["machine_learning", "python", "statistics"],
      "profile_strength": "established"
    },
    "learning_progress": {
      "trend": "improving",
      "consistency": "good"
    },
    "recommendations": [
      "Continue practicing your favorite topics",
      "Try exploring new subject areas",
      "Maintain consistent study schedule"
    ]
  },
  "generated_at": "2025-01-15T10:30:00Z"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/analytics \
  -H "Content-Type: application/json" \
  -d '"user_123"'
```

---

### 8. Generate Demo Data

Generate sample analytics data for testing.

```http
GET /demo-data
```

**Response:** `200 OK`
```json
{
  "status": "success",
  "message": "Demo data generated",
  "demo_users": ["demo_user_1", "demo_user_2", "demo_user_3"],
  "profiles_created": 3
}
```

**cURL Example:**
```bash
curl -X GET http://localhost:8000/demo-data
```

---

## ⚠️ Error Handling

### HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Request successful |
| 201 | Created | Resource created successfully |
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Authentication required |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Service temporarily unavailable |

### Error Response Format

```json
{
  "detail": "Detailed error message",
  "error_code": "SPECIFIC_ERROR_CODE",
  "timestamp": "2025-01-15T10:30:00Z",
  "path": "/api/endpoint",
  "suggestion": "How to fix the error"
}
```

### Common Error Codes

| Code | Description | Solution |
|------|-------------|----------|
| `INVALID_INPUT` | Invalid request parameters | Check request format |
| `TEXT_TOO_SHORT` | Text below minimum length | Provide longer text (20+ chars) |
| `TEXT_TOO_LONG` | Text exceeds maximum length | Reduce text length (<5000 chars) |
| `MODEL_ERROR` | AI model processing error | Retry or use fallback |
| `USER_NOT_FOUND` | User ID not found | Check user ID |
| `RATE_LIMIT_EXCEEDED` | Too many requests | Wait before retrying |

### Error Handling Examples

**Python:**
```python
import requests

try:
    response = requests.post(
        "http://localhost:8000/summarize",
        json={"text": "Short"},
        timeout=30
    )
    response.raise_for_status()
    data = response.json()
except requests.exceptions.HTTPError as e:
    print(f"HTTP Error: {e.response.status_code}")
    print(f"Detail: {e.response.json()['detail']}")
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
```

**JavaScript:**
```javascript
fetch('http://localhost:8000/summarize', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ text: 'Your text here' })
})
.then(response => {
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
  }
  return response.json();
})
.then(data => console.log(data))
.catch(error => console.error('Error:', error));
```

---

## 🚦 Rate Limiting

### Current Limits (Future Implementation)

| Tier | Requests/Minute | Requests/Hour | Requests/Day |
|------|-----------------|---------------|--------------|
| Free | 10 | 100 | 1000 |
| Basic | 60 | 1000 | 10000 |
| Pro | 300 | 5000 | 50000 |
| Enterprise | Unlimited | Unlimited | Unlimited |

### Rate Limit Headers

```http
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1642252800
```

### Rate Limit Exceeded Response

```json
{
  "detail": "Rate limit exceeded",
  "error_code": "RATE_LIMIT_EXCEEDED",
  "retry_after": 60,
  "limit": 60,
  "remaining": 0
}
```

---

## 💡 Examples

### Complete Study Session Workflow

```python
import requests

BASE_URL = "http://localhost:8000"
USER_ID = "user_123"

# 1. Summarize study material
text = """
Machine learning is a subset of artificial intelligence that enables 
systems to learn and improve from experience without being explicitly 
programmed. It focuses on developing computer programs that can access 
data and use it to learn for themselves.
"""

summary_response = requests.post(
    f"{BASE_URL}/summarize",
    json={"text": text, "max_length": 100}
)
summary = summary_response.json()
print(f"Summary: {summary['summary']}\n")

# 2. Generate questions
questions_response = requests.post(
    f"{BASE_URL}/generate-questions",
    json={"text": text, "num_questions": 3}
)
questions = questions_response.json()['questions']
print("Generated Questions:")
for i, q in enumerate(questions, 1):
    print(f"{i}. {q['question']} ({q['type']})")
print()

# 3. Chat with AI tutor
chat_response = requests.post(
    f"{BASE_URL}/chat",
    json={
        "question": "Can you explain supervised learning?",
        "context": text
    }
)
chat = chat_response.json()
print(f"AI Tutor: {chat['answer']}\n")

# 4. Track the session
track_response = requests.post(
    f"{BASE_URL}/track-interaction",
    json={
        "user_id": USER_ID,
        "session_data": {
            "topics_engaged": ["machine_learning"],
            "accuracy": 0.85,
            "session_duration": 30,
            "questions_attempted": 3,
            "questions_correct": 2
        }
    }
)
print(f"Session tracked: {track_response.json()['status']}\n")

# 5. Get recommendations
rec_response = requests.post(
    f"{BASE_URL}/recommendations",
    json={
        "user_id": USER_ID,
        "recommendation_type": "hybrid",
        "n_recommendations": 3
    }
)
recommendations = rec_response.json()['recommendations']
print("Recommendations:")
for rec in recommendations:
    print(f"- {rec['title']} (score: {rec['score']:.2f})")
print()

# 6. Get analytics
analytics_response = requests.post(
    f"{BASE_URL}/analytics",
    json=USER_ID
)
analytics = analytics_response.json()['analytics']
print(f"Total Sessions: {analytics['summary_stats']['total_sessions']}")
print(f"Average Accuracy: {analytics['summary_stats']['average_accuracy']:.2%}")
```

### Batch Processing

```python
import requests
from concurrent.futures import ThreadPoolExecutor

def process_text(text):
    """Process a single text through the API"""
    response = requests.post(
        "http://localhost:8000/summarize",
        json={"text": text}
    )
    return response.json()

texts = [
    "Text 1 content...",
    "Text 2 content...",
    "Text 3 content..."
]

# Process in parallel
with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(process_text, texts))

for i, result in enumerate(results, 1):
    print(f"Summary {i}: {result['summary']}")
```

---

## 📦 SDKs & Client Libraries

### Python SDK (Future)

```python
from edumentor import EdumentorClient

client = EdumentorClient(api_key="your_api_key")

# Summarize
summary = client.summarize("Your text here")

# Generate questions
questions = client.generate_questions("Your text here", num=5)

# Chat
response = client.chat("Your question", context="Study material")

# Get recommendations
recs = client.get_recommendations(user_id="user_123")
```

### JavaScript SDK (Future)

```javascript
import { EdumentorClient } from '@edumentor/sdk';

const client = new EdumentorClient({ apiKey: 'your_api_key' });

// Summarize
const summary = await client.summarize('Your text here');

// Generate questions
const questions = await client.generateQuestions('Your text here', { num: 5 });

// Chat
const response = await client.chat('Your question', { context: 'Study material' });
```

---

## 🔄 Webhooks (Future)

### Event Types

- `session.completed`: Study session finished
- `question.answered`: Question answered
- `recommendation.generated`: New recommendations available
- `analytics.updated`: Analytics data updated

### Webhook Payload

```json
{
  "event": "session.completed",
  "timestamp": "2025-01-15T10:30:00Z",
  "data": {
    "user_id": "user_123",
    "session_id": "session_456",
    "duration": 45,
    "accuracy": 0.85
  }
}
```

---

## 📝 Changelog

### Version 3.0.0 (Current)
- Added advanced analytics endpoints
- Improved recommendation engine
- Enhanced chat capabilities
- Added session tracking

### Version 2.0.0
- Added chatbot functionality
- Improved UI integration
- Added analytics dashboard

### Version 1.0.0
- Initial release
- Basic summarization
- Question generation

---

## 🆘 Support

**Documentation:** https://docs.edumentor.ai  
**API Status:** https://status.edumentor.ai  
**Support Email:** api-support@edumentor.ai  
**GitHub Issues:** https://github.com/edumentor/api/issues

---

**Last Updated:** January 2025  
**API Version:** 3.0.0
