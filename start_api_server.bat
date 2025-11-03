@echo off
echo Starting AI Study Companion API Server...
echo.
echo Server will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/api/docs
echo.
python -m uvicorn src.main_v2:app --reload --port 8000
