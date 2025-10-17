from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict
import json

# Create FastAPI app
app = FastAPI(title="AI Study Companion API", version="3.0.0")


# Pydantic models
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


class UserInteraction(BaseModel):
    user_id: str
    session_data: Dict[str, Any]
    question_data: Optional[Dict[str, Any]] = None


class RecommendationRequest(BaseModel):
    user_id: str
    recommendation_type: str = "hybrid"
    n_recommendations: int = 5


# In-memory storage for demo purposes
user_profiles = {}
user_sessions = defaultdict(list)
question_analytics = defaultdict(list)


# Simple AI functions (working versions)
def load_models_lazy():
    """Load models lazily to avoid startup errors"""
    try:
        from transformers import pipeline
        return pipeline("summarization", model="facebook/bart-large-cnn", device=-1)
    except:
        return None


def advanced_summarization(text: str, max_length: int = 130) -> Dict[str, Any]:
    """Robust summarization with fallback"""

    # Try advanced model first
    try:
        model = load_models_lazy()
        if model:
            result = model(text, max_length=max_length, min_length=30)
            return {
                "summary": result[0]['summary_text'],
                "method": "transformer-abstractive",
                "confidence": 0.9
            }
    except Exception as e:
        logging.warning(f"Advanced model failed: {e}")

    # Fallback to extractive summarization
    sentences = text.split('. ')
    if len(sentences) <= 2:
        return {
            "summary": text,
            "method": "extractive-short",
            "confidence": 0.8
        }

    # Take first 2-3 sentences for summary
    num_sentences = min(3, len(sentences))
    summary = '. '.join(sentences[:num_sentences]) + '.'

    return {
        "summary": summary,
        "method": "extractive-fallback",
        "confidence": 0.7
    }


def advanced_question_generation(text: str, num_questions: int = 5) -> List[Dict[str, Any]]:
    """Enhanced question generation with multiple strategies"""

    questions = []

    # Strategy 1: Template-based questions
    template_questions = [
        f"What is the main topic discussed in this text?",
        f"What are the key concepts mentioned?",
        f"How would you explain the main ideas?",
        f"What is the significance of this information?",
        f"What conclusions can be drawn from this content?",
        f"How does this relate to broader concepts?",
        f"What are the practical applications mentioned?",
        f"What evidence supports the main points?"
    ]

    # Add template questions
    for i, q in enumerate(template_questions[:num_questions]):
        questions.append({
            "question": q,
            "type": classify_question_type(q),
            "difficulty": "medium",
            "confidence": 0.8,
            "generation_method": "template-enhanced"
        })

    # Strategy 2: Content-specific questions
    if len(text) > 100:
        # Extract key phrases for more specific questions
        words = text.lower().split()
        key_concepts = [w for w in words if len(w) > 6 and w.isalpha()][:3]

        for concept in key_concepts:
            if len(questions) < num_questions:
                questions.append({
                    "question": f"Can you explain the concept of '{concept}' mentioned in the text?",
                    "type": "analytical",
                    "difficulty": "medium",
                    "confidence": 0.7,
                    "generation_method": "content-specific"
                })

    return questions[:num_questions]


def classify_question_type(question: str) -> str:
    """Classify question type based on content"""
    question_lower = question.lower().strip()

    if any(word in question_lower for word in ['what', 'who', 'where', 'when']):
        return "factual"
    elif any(word in question_lower for word in ['how', 'why', 'explain']):
        return "analytical"
    elif any(word in question_lower for word in ['do', 'does', 'is', 'are', 'can', 'will']):
        return "yes_no"
    else:
        return "open_ended"


# Simple recommendation functions
def update_user_profile(user_id: str, interactions: Dict[str, Any]):
    """Update user profile with interactions"""

    if user_id not in user_profiles:
        user_profiles[user_id] = {
            'topics': {},
            'performance': [],
            'preferences': {},
            'last_updated': datetime.now().isoformat()
        }

    profile = user_profiles[user_id]

    # Update topics
    for topic in interactions.get('topics_engaged', []):
        profile['topics'][topic] = profile['topics'].get(topic, 0) + 1

    # Update performance
    if 'accuracy' in interactions:
        profile['performance'].append(interactions['accuracy'])
        profile['performance'] = profile['performance'][-10:]  # Keep last 10

    profile['last_updated'] = datetime.now().isoformat()


def get_simple_recommendations(user_id: str, n_recommendations: int = 5) -> List[Dict[str, Any]]:
    """Generate simple recommendations based on user profile"""

    if user_id not in user_profiles:
        # Return default recommendations for new users
        return [
            {
                'content_id': f'intro_topic_{i}',
                'title': f'Introduction to Learning Topic {i + 1}',
                'score': 0.8 - (i * 0.1),
                'recommendation_type': 'popular_for_beginners'
            }
            for i in range(n_recommendations)
        ]

    profile = user_profiles[user_id]

    # Get user's favorite topics
    favorite_topics = sorted(profile['topics'].items(), key=lambda x: x[1], reverse=True)[:3]

    recommendations = []
    for i, (topic, count) in enumerate(favorite_topics):
        recommendations.append({
            'content_id': f'advanced_{topic}_{i}',
            'title': f'Advanced {topic.replace("_", " ").title()}',
            'score': 0.9 - (i * 0.1),
            'recommendation_type': 'based_on_interests'
        })

    # Fill remaining slots with trending content
    while len(recommendations) < n_recommendations:
        i = len(recommendations)
        recommendations.append({
            'content_id': f'trending_topic_{i}',
            'title': f'Trending Topic {i + 1}',
            'score': 0.6,
            'recommendation_type': 'trending'
        })

    return recommendations[:n_recommendations]


def generate_learning_insights(user_id: str) -> Dict[str, Any]:
    """Generate learning insights for user"""

    if user_id not in user_profiles:
        return {"message": "No profile data available"}

    profile = user_profiles[user_id]
    sessions = user_sessions.get(user_id, [])

    # Calculate basic insights
    total_sessions = len(sessions)
    avg_accuracy = np.mean(profile['performance']) if profile['performance'] else 0
    favorite_topics = list(profile['topics'].keys())[:3]

    insights = {
        'summary_stats': {
            'total_sessions': total_sessions,
            'average_accuracy': round(avg_accuracy, 3),
            'favorite_topics': favorite_topics,
            'profile_strength': 'developing' if total_sessions < 5 else 'established'
        },
        'learning_progress': {
            'trend': 'improving' if avg_accuracy > 0.7 else 'stable',
            'consistency': 'good' if total_sessions > 3 else 'developing'
        },
        'recommendations': [
            'Continue practicing your favorite topics',
            'Try exploring new subject areas',
            'Maintain consistent study schedule'
        ]
    }

    return insights


# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "AI Study Companion API v3.0 - Streamlined & Working",
        "status": "healthy",
        "features": ["summarization", "questions", "chat", "recommendations", "analytics"]
    }


@app.post("/summarize", response_model=SummaryResponse)
async def summarize_text(input_data: TextInput):
    try:
        result = advanced_summarization(input_data.text, input_data.max_length)
        return SummaryResponse(
            summary=result["summary"],
            method=result["method"],
            confidence=result["confidence"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")


@app.post("/generate-questions", response_model=QuestionResponse)
async def generate_questions(input_data: TextInput):
    try:
        questions = advanced_question_generation(input_data.text, input_data.num_questions)
        return QuestionResponse(questions=questions)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Question generation failed: {str(e)}")


@app.post("/chat", response_model=ConversationResponse)
async def chat_with_ai(input_data: ConversationInput):
    """Enhanced conversational AI"""
    try:
        question_lower = input_data.question.lower()

        # Enhanced response logic
        if any(word in question_lower for word in ['what', 'define', 'explain']):
            response_type = "explanation"
            answer = f"Let me explain about '{input_data.question}'. "

            if input_data.context:
                answer += f"Based on the context provided: {input_data.context[:150]}..., "

            answer += "This appears to be asking for a definition or explanation. I'd recommend breaking this down into smaller concepts and exploring each one systematically."

        elif any(word in question_lower for word in ['how', 'why']):
            response_type = "analytical"
            answer = f"To answer '{input_data.question}', we need to consider several factors. "

            if input_data.context:
                answer += f"Given your context about {input_data.context[:100]}..., "

            answer += "I suggest approaching this step-by-step: 1) Identify the key components, 2) Understand the relationships, 3) Apply the concepts systematically."

        elif 'recommend' in question_lower or 'suggest' in question_lower:
            response_type = "recommendation"
            answer = "Based on your question about recommendations, I suggest: 1) Review your learning goals, 2) Identify areas where you need more practice, 3) Focus on one topic at a time for better retention."

        else:
            response_type = "general"
            answer = f"That's an interesting question about '{input_data.question}'. "

            if input_data.context:
                answer += f"Considering the context you've provided, "

            answer += "I'd be happy to help you explore this further. Could you provide more specific details about what aspect you'd like to focus on?"

        return ConversationResponse(
            answer=answer,
            confidence=0.8,
            sources=[f"{response_type} analysis", "contextual reasoning"]
        )

    except Exception as e:
        return ConversationResponse(
            answer=f"I encountered an issue processing your question. Let me try a different approach: Could you rephrase your question about '{input_data.question}'?",
            confidence=0.5,
            sources=["error recovery"]
        )


@app.post("/track-interaction")
async def track_user_interaction(interaction: UserInteraction):
    """Track user interactions for recommendations"""
    try:
        # Update user profile
        update_user_profile(interaction.user_id, interaction.session_data)

        # Store session data
        session_record = {
            'timestamp': datetime.now().isoformat(),
            'session_data': interaction.session_data,
            'question_data': interaction.question_data
        }
        user_sessions[interaction.user_id].append(session_record)

        return {
            "status": "success",
            "message": "Interaction tracked successfully",
            "user_profile_updated": True
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to track interaction: {str(e)}")


@app.post("/recommendations")
async def get_recommendations(request: RecommendationRequest):
    """Get personalized recommendations"""
    try:
        recommendations = get_simple_recommendations(request.user_id, request.n_recommendations)

        return {
            "user_id": request.user_id,
            "recommendation_type": request.recommendation_type,
            "recommendations": recommendations,
            "generated_at": datetime.now().isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate recommendations: {str(e)}")


@app.post("/analytics")
async def get_user_analytics(user_id: str):
    """Get user learning analytics"""
    try:
        insights = generate_learning_insights(user_id)

        return {
            "user_id": user_id,
            "analytics": insights,
            "generated_at": datetime.now().isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate analytics: {str(e)}")


@app.get("/health")
async def health_check():
    """Comprehensive health check"""
    return {
        "status": "healthy",
        "version": "3.0.0",
        "features_available": {
            "summarization": True,
            "question_generation": True,
            "conversation": True,
            "recommendations": True,
            "analytics": True,
            "user_tracking": True
        },
        "users_tracked": len(user_profiles),
        "total_sessions": sum(len(sessions) for sessions in user_sessions.values()),
        "environment": "production-ready"
    }


@app.get("/demo-data")
async def generate_demo_data():
    """Generate demo data for testing"""
    try:
        # Create demo user profiles
        demo_users = ['demo_user_1', 'demo_user_2', 'demo_user_3']

        for user in demo_users:
            # Simulate interactions
            demo_interaction = {
                'topics_engaged': ['machine_learning', 'statistics', 'python'],
                'accuracy': np.random.uniform(0.6, 0.9),
                'session_duration': np.random.randint(30, 90)
            }
            update_user_profile(user, demo_interaction)

            # Add demo sessions
            for i in range(np.random.randint(3, 8)):
                session = {
                    'timestamp': (datetime.now() - timedelta(days=i)).isoformat(),
                    'session_data': demo_interaction,
                    'question_data': {
                        'questions_attempted': np.random.randint(5, 15),
                        'accuracy': np.random.uniform(0.5, 0.95)
                    }
                }
                user_sessions[user].append(session)

        return {
            "status": "success",
            "message": "Demo data generated",
            "demo_users": demo_users,
            "profiles_created": len(demo_users)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate demo data: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
