# 🚀 Quick Start Guide - AI Study Companion

**Get the AI Study Companion running in 5 minutes!**

---

## 📋 Prerequisites

Before starting, ensure you have:
- ✅ Python 3.9+ installed
- ✅ pip (Python package manager)
- ✅ 4GB+ RAM (for AI models)
- ✅ Internet connection (for first-time model downloads)

---

## ⚡ Quick Start (3 Steps)

### **Step 1: Install Dependencies**

#### Option A: Automated Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**Linux/macOS:**
```bash
chmod +x setup.sh
./setup.sh
```

#### Option B: Manual Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -r requirements-dev.txt
```

### **Step 2: Start the Backend API**

Open a terminal and run:
```bash
uvicorn src.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

**Backend is now running at:** http://localhost:8000

### **Step 3: Start the Frontend UI**

Open a **NEW terminal** (keep backend running) and run:
```bash
streamlit run src/frontend/app.py
```

You should see:
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

**Frontend is now running at:** http://localhost:8501

---

## 🎉 You're Ready!

Open your browser and go to: **http://localhost:8501**

You should see the AI Study Companion interface with 5 pages:
1. 📚 Study Session
2. 💬 AI Tutor Chat
3. 📊 Progress Dashboard
4. 🔬 Analytics Lab
5. ⚙️ Settings

---

## 🧪 Verify Installation

### Quick Health Check

Open a new terminal and run:
```bash
python quick_test.py
```

You should see:
```
================================================================================
Quick API Test Results
================================================================================

1. Testing Health Endpoint...
   Status: 200
   Result: ✅ PASS

2. Testing Summarization Endpoint...
   Status: 200
   Result: ✅ PASS

... (all 7 tests should pass)
```

### API Documentation

Visit: **http://localhost:8000/docs**

You'll see the interactive API documentation (Swagger UI) where you can test all endpoints.

---

## 📖 Usage Examples

### Example 1: Summarize Text

1. Go to **📚 Study Session** page
2. Paste this text:
   ```
   Machine learning is a subset of artificial intelligence that enables 
   computers to learn from data without being explicitly programmed. It 
   uses algorithms to identify patterns and make decisions.
   ```
3. Click **"🔍 Analyze with AI"**
4. View the summary and generated questions!

### Example 2: Chat with AI Tutor

1. Go to **💬 AI Tutor Chat** page
2. Type: "What is machine learning?"
3. Click **"Send"** or press **Ctrl+Enter**
4. Get an AI-powered response!

### Example 3: View Analytics

1. Go to **📊 Progress Dashboard**
2. View your study statistics
3. See question metrics and activity charts

---

## 🔧 Troubleshooting

### Issue: "Module not found"

**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: "Port already in use"

**Solution for Backend (8000):**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/macOS
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn src.main:app --reload --port 8001
```

**Solution for Frontend (8501):**
```bash
streamlit run src/frontend/app.py --server.port 8502
```

### Issue: "Model loading is slow"

**Expected Behavior:**
- First time: 30-60 seconds (downloading models)
- Subsequent runs: 5-10 seconds (using cached models)

**Solution:** Be patient on first run. Models are cached after download.

### Issue: "Connection refused"

**Check:**
1. Is backend running? (http://localhost:8000/health)
2. Is frontend running? (http://localhost:8501)
3. Are both terminals still open?

**Solution:**
```bash
# Restart backend
uvicorn src.main:app --reload

# Restart frontend (in new terminal)
streamlit run src/frontend/app.py
```

---

## 🎯 Common Commands

### Start Services
```bash
# Backend
uvicorn src.main:app --reload

# Frontend
streamlit run src/frontend/app.py

# Both (in separate terminals)
```

### Stop Services
```bash
# Press Ctrl+C in each terminal
```

### Run Tests
```bash
# Quick tests
python quick_test.py

# Full test suite
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

### Check API Health
```bash
# Using curl
curl http://localhost:8000/health

# Using Python
python -c "import requests; print(requests.get('http://localhost:8000/health').json())"

# Using browser
# Visit: http://localhost:8000/health
```

---

## 📱 Access Points

### Frontend (User Interface)
- **URL:** http://localhost:8501
- **Purpose:** Main user interface
- **Features:** Study session, chat, analytics

### Backend API
- **URL:** http://localhost:8000
- **Purpose:** REST API endpoints
- **Health Check:** http://localhost:8000/health

### API Documentation
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Purpose:** Interactive API testing

---

## 🔑 Keyboard Shortcuts

When using the frontend:
- **Ctrl+Enter:** Submit text for analysis
- **Ctrl+E:** Export data (when available)
- **Ctrl+C:** Stop services (in terminal)

---

## 📊 System Requirements

### Minimum Requirements
- **CPU:** 2 cores
- **RAM:** 4GB
- **Storage:** 2GB free space
- **Python:** 3.9+

### Recommended Requirements
- **CPU:** 4+ cores
- **RAM:** 8GB+
- **Storage:** 5GB free space
- **Python:** 3.10+

---

## 🎓 Next Steps

### Learn More
1. Read **USER_GUIDE.md** for detailed features
2. Read **DEVELOPER_GUIDE.md** for technical details
3. Read **API_DOCUMENTATION.md** for API reference

### Explore Features
1. Try different text inputs
2. Generate various question types
3. Chat with the AI tutor
4. View your progress analytics
5. Customize settings

### Development
1. Read **TESTING_GUIDE.md** for testing
2. Run tests: `pytest tests/ -v`
3. Check coverage: `pytest --cov=src`
4. Read code in `src/` directory

---

## 🐛 Getting Help

### Check Documentation
- **USER_GUIDE.md** - User manual
- **DEVELOPER_GUIDE.md** - Technical guide
- **API_DOCUMENTATION.md** - API reference
- **TESTING_GUIDE.md** - Testing guide

### Common Issues
1. **Models not loading:** Wait for first-time download
2. **Port conflicts:** Use different ports
3. **Import errors:** Reinstall dependencies
4. **Slow performance:** Check system resources

### Debug Mode
```bash
# Backend with debug logs
uvicorn src.main:app --reload --log-level debug

# Frontend with debug
streamlit run src/frontend/app.py --logger.level=debug
```

---

## 📝 Quick Reference

### Essential Commands
```bash
# Install
pip install -r requirements.txt

# Start Backend
uvicorn src.main:app --reload

# Start Frontend
streamlit run src/frontend/app.py

# Test
python quick_test.py

# Full Tests
pytest tests/ -v
```

### Essential URLs
- Frontend: http://localhost:8501
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

---

## ✅ Verification Checklist

Before proceeding to Week 2, verify:

- [ ] Dependencies installed successfully
- [ ] Backend starts without errors
- [ ] Frontend loads in browser
- [ ] Health check returns 200 OK
- [ ] Can summarize text
- [ ] Can generate questions
- [ ] Can chat with AI
- [ ] All 5 pages accessible
- [ ] Quick tests pass (7/7)

---

## 🎉 Success!

If you can:
1. ✅ Access http://localhost:8501
2. ✅ See the AI Study Companion interface
3. ✅ Summarize text successfully
4. ✅ Generate questions
5. ✅ Chat with AI tutor

**You're ready to use the AI Study Companion! 🚀**

---

## 📞 Summary

**To run the project:**

1. **Install:** `pip install -r requirements.txt`
2. **Backend:** `uvicorn src.main:app --reload`
3. **Frontend:** `streamlit run src/frontend/app.py` (new terminal)
4. **Access:** http://localhost:8501

**That's it! Enjoy your AI Study Companion! 🎓**

---

**Last Updated:** January 15, 2025  
**Version:** 3.0.0  
**Status:** Production Ready ✅
