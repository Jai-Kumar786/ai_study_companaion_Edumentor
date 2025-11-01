@echo off
REM AI Study Companion - Setup Script for Windows
REM Automated setup for development environment

echo ==========================================
echo AI Study Companion - Setup Script
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.9 or higher
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found
echo.

REM Check pip
echo Checking pip...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip not found. Please install pip
    pause
    exit /b 1
)
echo [OK] pip found
echo.

REM Create virtual environment
echo Setting up virtual environment...
if exist venv (
    echo [INFO] Virtual environment already exists
    set /p RECREATE="Do you want to recreate it? (y/n): "
    if /i "%RECREATE%"=="y" (
        rmdir /s /q venv
        python -m venv venv
        echo [OK] Virtual environment recreated
    )
) else (
    python -m venv venv
    echo [OK] Virtual environment created
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1
echo [OK] pip upgraded
echo.

REM Install dependencies
echo Installing dependencies...
echo [INFO] This may take several minutes (downloading AI models)...
if exist requirements.txt (
    pip install -r requirements.txt
    echo [OK] Dependencies installed
) else (
    echo [ERROR] requirements.txt not found
    pause
    exit /b 1
)
echo.

REM Create necessary directories
echo Creating project directories...
if not exist tests mkdir tests
if not exist logs mkdir logs
if not exist data mkdir data
if not exist models mkdir models
if not exist .cache mkdir .cache
echo [OK] Directories created
echo.

REM Create .env file if it doesn't exist
echo Setting up environment variables...
if not exist .env (
    (
        echo # API Configuration
        echo API_HOST=0.0.0.0
        echo API_PORT=8000
        echo DEBUG=True
        echo.
        echo # Model Configuration
        echo MODEL_CACHE_DIR=~/.cache/huggingface/
        echo USE_GPU=False
        echo.
        echo # Database ^(future^)
        echo DATABASE_URL=postgresql://user:password@localhost/edumentor
        echo.
        echo # Security ^(future^)
        echo SECRET_KEY=your-secret-key-here-change-in-production
        echo JWT_ALGORITHM=HS256
        echo ACCESS_TOKEN_EXPIRE_MINUTES=30
        echo.
        echo # Logging
        echo LOG_LEVEL=INFO
        echo LOG_FILE=logs/app.log
    ) > .env
    echo [OK] .env file created
) else (
    echo [INFO] .env file already exists
)
echo.

REM Create .gitignore if it doesn't exist
echo Setting up .gitignore...
if not exist .gitignore (
    (
        echo # Python
        echo __pycache__/
        echo *.py[cod]
        echo *$py.class
        echo *.so
        echo .Python
        echo venv/
        echo env/
        echo ENV/
        echo .venv
        echo.
        echo # IDE
        echo .vscode/
        echo .idea/
        echo *.swp
        echo *.swo
        echo *~
        echo.
        echo # Environment
        echo .env
        echo .env.local
        echo.
        echo # Logs
        echo logs/
        echo *.log
        echo.
        echo # Data
        echo data/
        echo *.db
        echo *.sqlite
        echo.
        echo # Models
        echo models/
        echo .cache/
        echo.
        echo # OS
        echo .DS_Store
        echo Thumbs.db
        echo.
        echo # Testing
        echo .pytest_cache/
        echo .coverage
        echo htmlcov/
        echo *.cover
        echo.
        echo # Distribution
        echo dist/
        echo build/
        echo *.egg-info/
    ) > .gitignore
    echo [OK] .gitignore created
) else (
    echo [INFO] .gitignore already exists
)
echo.

REM Download AI models (optional)
set /p DOWNLOAD="Do you want to download AI models now? (y/n): "
if /i "%DOWNLOAD%"=="y" (
    echo [INFO] Downloading AI models ^(this may take 5-10 minutes^)...
    python -c "from transformers import pipeline; print('Downloading summarization model...'); pipeline('summarization', model='sshleifer/distilbart-cnn-12-6'); print('Downloading question generation model...'); from transformers import T5Tokenizer, T5ForConditionalGeneration; T5Tokenizer.from_pretrained('t5-small'); T5ForConditionalGeneration.from_pretrained('t5-small'); print('Downloading QA model...'); pipeline('question-answering', model='distilbert-base-cased-distilled-squad'); print('Downloading sentence transformer...'); from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2'); print('All models downloaded successfully!')"
    echo [OK] AI models downloaded
) else (
    echo [INFO] Models will be downloaded on first use
)
echo.

REM Test installation
echo Testing installation...
python -c "import fastapi; import streamlit; import transformers; import torch; print('All core packages imported successfully!')"
if %errorlevel% equ 0 (
    echo [OK] Installation test passed
) else (
    echo [ERROR] Installation test failed
)
echo.

REM Create quick start scripts
echo Creating quick start scripts...

REM Backend start script
(
    echo @echo off
    echo call venv\Scripts\activate.bat
    echo echo Starting FastAPI backend on http://localhost:8000
    echo uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
) > start_backend.bat
echo [OK] Backend start script created ^(start_backend.bat^)

REM Frontend start script
(
    echo @echo off
    echo call venv\Scripts\activate.bat
    echo echo Starting Streamlit frontend on http://localhost:8501
    echo streamlit run src/frontend/app.py --server.port 8501
) > start_frontend.bat
echo [OK] Frontend start script created ^(start_frontend.bat^)

REM Combined start script
(
    echo @echo off
    echo echo Starting AI Study Companion...
    echo echo.
    echo.
    echo echo Starting backend...
    echo start "Backend" cmd /k start_backend.bat
    echo.
    echo timeout /t 3 /nobreak ^>nul
    echo.
    echo echo Starting frontend...
    echo start "Frontend" cmd /k start_frontend.bat
    echo.
    echo echo.
    echo echo ==========================================
    echo echo AI Study Companion is running!
    echo echo ==========================================
    echo echo Backend:  http://localhost:8000
    echo echo Frontend: http://localhost:8501
    echo echo API Docs: http://localhost:8000/docs
    echo echo.
    echo echo Press any key to stop all services...
    echo pause ^>nul
    echo.
    echo taskkill /FI "WINDOWTITLE eq Backend*" /F ^>nul 2^>^&1
    echo taskkill /FI "WINDOWTITLE eq Frontend*" /F ^>nul 2^>^&1
) > start_all.bat
echo [OK] Combined start script created ^(start_all.bat^)

REM Print summary
echo.
echo ==========================================
echo Setup Complete! 🎉
echo ==========================================
echo.
echo Quick Start Commands:
echo.
echo   Start backend only:
echo     start_backend.bat
echo.
echo   Start frontend only:
echo     start_frontend.bat
echo.
echo   Start both services:
echo     start_all.bat
echo.
echo   Or manually:
echo     venv\Scripts\activate.bat
echo     uvicorn src.main:app --reload
echo     streamlit run src/frontend/app.py
echo.
echo Documentation:
echo   User Guide:      USER_GUIDE.md
echo   Developer Guide: DEVELOPER_GUIDE.md
echo   API Docs:        API_DOCUMENTATION.md
echo.
echo Next Steps:
echo   1. Review the documentation
echo   2. Start the services with start_all.bat
echo   3. Open http://localhost:8501 in your browser
echo   4. Start learning! 📚
echo.
echo ==========================================
echo.
pause
