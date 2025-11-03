"""
Question API endpoints using repository pattern
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from src.database.schemas import QuestionCreate, QuestionUpdate, QuestionResponse
from src.database.repository import QuestionRepository, SessionRepository
from src.api.dependencies import get_db

router = APIRouter(prefix="/questions", tags=["questions"])


@router.post("/", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
async def create_question(
    question_data: QuestionCreate,
    session_id: int,
    db: Session = Depends(get_db)
):
    """
    Create a new question for a study session.
    
    - **session_id**: ID of the study session
    - **question_text**: The question text
    - **question_type**: Type of question (multiple_choice, short_answer, etc.)
    - **difficulty**: Difficulty level (easy, medium, hard)
    - **correct_answer**: The correct answer
    - **options**: Optional list of answer options
    """
    # Verify session exists
    session_repo = SessionRepository(db)
    if not session_repo.exists(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    question_repo = QuestionRepository(db)
    
    try:
        question = question_repo.create_question(question_data.dict(), session_id)
        return question
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create question: {str(e)}"
        )


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    question_id: int,
    db: Session = Depends(get_db)
):
    """Get question by ID"""
    question_repo = QuestionRepository(db)
    question = question_repo.get(question_id)
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    return question


@router.get("/session/{session_id}", response_model=List[QuestionResponse])
async def get_session_questions(
    session_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get all questions for a specific session.
    
    - **session_id**: Session ID
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    """
    # Verify session exists
    session_repo = SessionRepository(db)
    if not session_repo.exists(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    question_repo = QuestionRepository(db)
    
    try:
        questions = question_repo.get_session_questions(session_id, skip=skip, limit=limit)
        return questions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get questions: {str(e)}"
        )


@router.post("/{question_id}/answer", response_model=QuestionResponse)
async def record_answer(
    question_id: int,
    user_answer: str,
    time_taken_seconds: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """
    Record a user's answer to a question.
    
    - **question_id**: Question ID
    - **user_answer**: The user's answer
    - **time_taken_seconds**: Optional time taken to answer
    
    Returns the question with updated answer information.
    """
    question_repo = QuestionRepository(db)
    
    question = question_repo.get(question_id)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    if question.answered_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question has already been answered"
        )
    
    try:
        updated_question = question_repo.record_answer(
            question_id,
            user_answer=user_answer,
            time_taken_seconds=time_taken_seconds
        )
        return updated_question
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to record answer: {str(e)}"
        )


@router.get("/session/{session_id}/statistics")
async def get_question_statistics(
    session_id: int,
    db: Session = Depends(get_db)
):
    """
    Get question statistics for a session.
    
    Returns:
    - Total questions
    - Answered questions
    - Correct answers
    - Accuracy rate
    - Average time per question
    - Difficulty breakdown
    """
    # Verify session exists
    session_repo = SessionRepository(db)
    if not session_repo.exists(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    question_repo = QuestionRepository(db)
    
    try:
        stats = question_repo.get_question_statistics(session_id)
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )


@router.get("/session/{session_id}/unanswered", response_model=List[QuestionResponse])
async def get_unanswered_questions(
    session_id: int,
    db: Session = Depends(get_db)
):
    """Get all unanswered questions for a session"""
    # Verify session exists
    session_repo = SessionRepository(db)
    if not session_repo.exists(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    question_repo = QuestionRepository(db)
    
    try:
        questions = question_repo.get_unanswered_questions(session_id)
        return questions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get unanswered questions: {str(e)}"
        )


@router.get("/session/{session_id}/by-difficulty/{difficulty}", response_model=List[QuestionResponse])
async def get_questions_by_difficulty(
    session_id: int,
    difficulty: str,
    db: Session = Depends(get_db)
):
    """
    Get questions filtered by difficulty level.
    
    - **session_id**: Session ID
    - **difficulty**: Difficulty level (easy, medium, hard)
    """
    # Verify session exists
    session_repo = SessionRepository(db)
    if not session_repo.exists(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    valid_difficulties = ['easy', 'medium', 'hard']
    if difficulty not in valid_difficulties:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid difficulty. Must be one of: {', '.join(valid_difficulties)}"
        )
    
    question_repo = QuestionRepository(db)
    
    try:
        questions = question_repo.get_questions_by_difficulty(session_id, difficulty)
        return questions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get questions: {str(e)}"
        )


@router.get("/session/{session_id}/by-type/{question_type}", response_model=List[QuestionResponse])
async def get_questions_by_type(
    session_id: int,
    question_type: str,
    db: Session = Depends(get_db)
):
    """
    Get questions filtered by type.
    
    - **session_id**: Session ID
    - **question_type**: Question type (multiple_choice, short_answer, true_false, etc.)
    """
    # Verify session exists
    session_repo = SessionRepository(db)
    if not session_repo.exists(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    question_repo = QuestionRepository(db)
    
    try:
        questions = question_repo.get_questions_by_type(session_id, question_type)
        return questions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get questions: {str(e)}"
        )


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: int,
    question_data: QuestionUpdate,
    db: Session = Depends(get_db)
):
    """Update question information"""
    question_repo = QuestionRepository(db)
    
    question = question_repo.get(question_id)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    try:
        updated_question = question_repo.update(question_id, question_data.dict(exclude_unset=True))
        return updated_question
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update question: {str(e)}"
        )


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    question_id: int,
    db: Session = Depends(get_db)
):
    """Delete a question"""
    question_repo = QuestionRepository(db)
    
    question = question_repo.get(question_id)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    try:
        question_repo.delete(question_id)
        return None
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete question: {str(e)}"
        )


@router.get("/session/{session_id}/performance-analysis")
async def get_performance_analysis(
    session_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed performance analysis for questions in a session.
    
    Returns:
    - Accuracy by difficulty
    - Accuracy by question type
    - Time analysis
    - Strengths and weaknesses
    """
    # Verify session exists
    session_repo = SessionRepository(db)
    if not session_repo.exists(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    question_repo = QuestionRepository(db)
    
    try:
        from sqlalchemy import func
        from src.database.models import Question
        
        # Get all questions for the session
        questions = question_repo.get_session_questions(session_id)
        
        if not questions:
            return {
                "session_id": session_id,
                "message": "No questions found for this session"
            }
        
        # Calculate statistics
        total_questions = len(questions)
        answered_questions = [q for q in questions if q.answered_at]
        correct_answers = [q for q in answered_questions if q.is_correct]
        
        # Accuracy by difficulty
        difficulty_stats = {}
        for difficulty in ['easy', 'medium', 'hard']:
            diff_questions = [q for q in answered_questions if q.difficulty == difficulty]
            if diff_questions:
                correct = len([q for q in diff_questions if q.is_correct])
                difficulty_stats[difficulty] = {
                    "total": len(diff_questions),
                    "correct": correct,
                    "accuracy": correct / len(diff_questions)
                }
        
        # Accuracy by type
        type_stats = {}
        question_types = set(q.question_type for q in questions)
        for qtype in question_types:
            type_questions = [q for q in answered_questions if q.question_type == qtype]
            if type_questions:
                correct = len([q for q in type_questions if q.is_correct])
                type_stats[qtype] = {
                    "total": len(type_questions),
                    "correct": correct,
                    "accuracy": correct / len(type_questions)
                }
        
        # Time analysis
        timed_questions = [q for q in answered_questions if q.time_taken_seconds]
        avg_time = sum(q.time_taken_seconds for q in timed_questions) / len(timed_questions) if timed_questions else 0
        
        # Identify strengths and weaknesses
        strengths = [k for k, v in difficulty_stats.items() if v.get('accuracy', 0) >= 0.8]
        weaknesses = [k for k, v in difficulty_stats.items() if v.get('accuracy', 0) < 0.6]
        
        return {
            "session_id": session_id,
            "overall_statistics": {
                "total_questions": total_questions,
                "answered": len(answered_questions),
                "correct": len(correct_answers),
                "accuracy": len(correct_answers) / len(answered_questions) if answered_questions else 0
            },
            "accuracy_by_difficulty": difficulty_stats,
            "accuracy_by_type": type_stats,
            "time_analysis": {
                "average_time_seconds": avg_time,
                "questions_timed": len(timed_questions)
            },
            "insights": {
                "strengths": strengths,
                "weaknesses": weaknesses,
                "recommendations": [
                    f"Focus on {', '.join(weaknesses)} difficulty questions" if weaknesses else "Great performance across all difficulty levels!",
                    f"You excel at {', '.join(strengths)} questions" if strengths else "Keep practicing to build strengths"
                ]
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get performance analysis: {str(e)}"
        )
