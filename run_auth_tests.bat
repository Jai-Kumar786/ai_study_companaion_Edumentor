@echo off
echo Starting Authentication Tests...
echo.
echo Make sure the API server is running on http://localhost:8000
echo If not, start it with: python -m uvicorn src.main_v2:app --reload
echo.
pause
echo.
python scripts/test_authentication.py
pause
