#!/bin/bash

# AI Study Companion - Setup Script
# Automated setup for development environment

set -e  # Exit on error

echo "=========================================="
echo "AI Study Companion - Setup Script"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check Python version
echo "Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)
    
    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 9 ]; then
        print_success "Python $PYTHON_VERSION found"
        PYTHON_CMD="python3"
    else
        print_error "Python 3.9+ required, found $PYTHON_VERSION"
        exit 1
    fi
else
    print_error "Python 3 not found. Please install Python 3.9 or higher"
    exit 1
fi

# Check pip
echo ""
echo "Checking pip..."
if command -v pip3 &> /dev/null; then
    print_success "pip3 found"
    PIP_CMD="pip3"
elif command -v pip &> /dev/null; then
    print_success "pip found"
    PIP_CMD="pip"
else
    print_error "pip not found. Please install pip"
    exit 1
fi

# Create virtual environment
echo ""
echo "Setting up virtual environment..."
if [ -d "venv" ]; then
    print_info "Virtual environment already exists"
    read -p "Do you want to recreate it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf venv
        $PYTHON_CMD -m venv venv
        print_success "Virtual environment recreated"
    fi
else
    $PYTHON_CMD -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip..."
$PIP_CMD install --upgrade pip > /dev/null 2>&1
print_success "pip upgraded"

# Install dependencies
echo ""
echo "Installing dependencies..."
print_info "This may take several minutes (downloading AI models)..."

if [ -f "requirements.txt" ]; then
    $PIP_CMD install -r requirements.txt
    print_success "Dependencies installed"
else
    print_error "requirements.txt not found"
    exit 1
fi

# Create necessary directories
echo ""
echo "Creating project directories..."
mkdir -p tests
mkdir -p logs
mkdir -p data
mkdir -p models
mkdir -p .cache
print_success "Directories created"

# Create .env file if it doesn't exist
echo ""
echo "Setting up environment variables..."
if [ ! -f ".env" ]; then
    cat > .env << EOF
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
SECRET_KEY=your-secret-key-here-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
EOF
    print_success ".env file created"
else
    print_info ".env file already exists"
fi

# Create .gitignore if it doesn't exist
echo ""
echo "Setting up .gitignore..."
if [ ! -f ".gitignore" ]; then
    cat > .gitignore << EOF
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Environment
.env
.env.local

# Logs
logs/
*.log

# Data
data/
*.db
*.sqlite

# Models
models/
.cache/

# OS
.DS_Store
Thumbs.db

# Testing
.pytest_cache/
.coverage
htmlcov/
*.cover

# Distribution
dist/
build/
*.egg-info/
EOF
    print_success ".gitignore created"
else
    print_info ".gitignore already exists"
fi

# Download AI models (optional)
echo ""
read -p "Do you want to download AI models now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Downloading AI models (this may take 5-10 minutes)..."
    $PYTHON_CMD -c "
from transformers import pipeline
print('Downloading summarization model...')
pipeline('summarization', model='sshleifer/distilbart-cnn-12-6')
print('Downloading question generation model...')
from transformers import T5Tokenizer, T5ForConditionalGeneration
T5Tokenizer.from_pretrained('t5-small')
T5ForConditionalGeneration.from_pretrained('t5-small')
print('Downloading QA model...')
pipeline('question-answering', model='distilbert-base-cased-distilled-squad')
print('Downloading sentence transformer...')
from sentence_transformers import SentenceTransformer
SentenceTransformer('all-MiniLM-L6-v2')
print('All models downloaded successfully!')
"
    print_success "AI models downloaded"
else
    print_info "Models will be downloaded on first use"
fi

# Test installation
echo ""
echo "Testing installation..."
$PYTHON_CMD -c "
import fastapi
import streamlit
import transformers
import torch
print('All core packages imported successfully!')
" && print_success "Installation test passed" || print_error "Installation test failed"

# Create quick start scripts
echo ""
echo "Creating quick start scripts..."

# Backend start script
cat > start_backend.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
echo "Starting FastAPI backend on http://localhost:8000"
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
EOF
chmod +x start_backend.sh
print_success "Backend start script created (start_backend.sh)"

# Frontend start script
cat > start_frontend.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
echo "Starting Streamlit frontend on http://localhost:8501"
streamlit run src/frontend/app.py --server.port 8501
EOF
chmod +x start_frontend.sh
print_success "Frontend start script created (start_frontend.sh)"

# Combined start script
cat > start_all.sh << 'EOF'
#!/bin/bash
echo "Starting AI Study Companion..."
echo ""

# Start backend in background
echo "Starting backend..."
./start_backend.sh &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start frontend
echo "Starting frontend..."
./start_frontend.sh &
FRONTEND_PID=$!

echo ""
echo "=========================================="
echo "AI Study Companion is running!"
echo "=========================================="
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:8501"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
EOF
chmod +x start_all.sh
print_success "Combined start script created (start_all.sh)"

# Print summary
echo ""
echo "=========================================="
echo "Setup Complete! 🎉"
echo "=========================================="
echo ""
echo "Quick Start Commands:"
echo ""
echo "  Start backend only:"
echo "    ./start_backend.sh"
echo ""
echo "  Start frontend only:"
echo "    ./start_frontend.sh"
echo ""
echo "  Start both services:"
echo "    ./start_all.sh"
echo ""
echo "  Or manually:"
echo "    source venv/bin/activate"
echo "    uvicorn src.main:app --reload"
echo "    streamlit run src/frontend/app.py"
echo ""
echo "Documentation:"
echo "  User Guide:      USER_GUIDE.md"
echo "  Developer Guide: DEVELOPER_GUIDE.md"
echo "  API Docs:        API_DOCUMENTATION.md"
echo ""
echo "Next Steps:"
echo "  1. Review the documentation"
echo "  2. Start the services with ./start_all.sh"
echo "  3. Open http://localhost:8501 in your browser"
echo "  4. Start learning! 📚"
echo ""
echo "=========================================="
