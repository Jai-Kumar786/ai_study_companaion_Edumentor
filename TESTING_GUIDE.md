# AI Study Companion - Testing Guide

Complete guide for testing the AI Study Companion application.

---

## 📚 Table of Contents

1. [Overview](#overview)
2. [Test Structure](#test-structure)
3. [Running Tests](#running-tests)
4. [Test Coverage](#test-coverage)
5. [Writing Tests](#writing-tests)
6. [CI/CD Integration](#cicd-integration)
7. [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

### Test Suite Components

The test suite includes:
- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test component interactions
- **API Tests**: Test all REST endpoints
- **Model Tests**: Test AI/ML components
- **Performance Tests**: Test system performance

### Test Statistics

- **Total Test Files**: 3
- **Total Test Cases**: 100+
- **Coverage Target**: 80%+
- **Test Types**: Unit, Integration, API, Performance

---

## 📁 Test Structure

```
tests/
├── __init__.py                 # Test package initialization
├── test_api.py                 # API endpoint tests (50+ tests)
├── test_models.py              # AI model tests (20+ tests)
├── test_integration.py         # Integration tests (30+ tests)
└── conftest.py                 # Shared fixtures (to be created)

Configuration Files:
├── pytest.ini                  # Pytest configuration
├── .github/workflows/ci.yml    # CI/CD pipeline
└── requirements-dev.txt        # Development dependencies
```

---

## 🚀 Running Tests

### Prerequisites

```bash
# Install test dependencies
pip install -r requirements-dev.txt

# Or install specific packages
pip install pytest pytest-cov pytest-asyncio
```

### Basic Test Commands

#### Run All Tests
```bash
pytest
```

#### Run with Verbose Output
```bash
pytest -v
```

#### Run Specific Test File
```bash
pytest tests/test_api.py
pytest tests/test_models.py
pytest tests/test_integration.py
```

#### Run Specific Test Class
```bash
pytest tests/test_api.py::TestHealthEndpoint
```

#### Run Specific Test Function
```bash
pytest tests/test_api.py::TestHealthEndpoint::test_health_check_success
```

#### Run Tests by Marker
```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

### Advanced Test Commands

#### Run with Coverage
```bash
# Generate coverage report
pytest --cov=src --cov-report=html

# View coverage in terminal
pytest --cov=src --cov-report=term-missing

# Generate XML coverage for CI
pytest --cov=src --cov-report=xml
```

#### Run Tests in Parallel
```bash
# Install pytest-xdist
pip install pytest-xdist

# Run tests in parallel
pytest -n auto
```

#### Run Tests with Timeout
```bash
# Install pytest-timeout
pip install pytest-timeout

# Run with 30 second timeout per test
pytest --timeout=30
```

#### Stop on First Failure
```bash
pytest -x
```

#### Run Last Failed Tests
```bash
pytest --lf
```

#### Run Failed Tests First
```bash
pytest --ff
```

---

## 📊 Test Coverage

### Viewing Coverage Reports

#### HTML Report
```bash
pytest --cov=src --cov-report=html
# Open htmlcov/index.html in browser
```

#### Terminal Report
```bash
pytest --cov=src --cov-report=term-missing
```

#### Coverage by Module
```bash
pytest --cov=src --cov-report=term-missing:skip-covered
```

### Coverage Goals

| Component | Target | Current |
|-----------|--------|---------|
| API Endpoints | 90% | TBD |
| AI Models | 80% | TBD |
| Analytics | 85% | TBD |
| Recommendations | 85% | TBD |
| Overall | 80% | TBD |

---

## ✍️ Writing Tests

### Test Structure

```python
import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

class TestFeatureName:
    """Test description"""
    
    @pytest.fixture
    def setup_data(self):
        """Setup test data"""
        return {"key": "value"}
    
    def test_feature_success(self, setup_data):
        """Test successful case"""
        response = client.get("/endpoint")
        assert response.status_code == 200
        
    def test_feature_failure(self):
        """Test failure case"""
        response = client.get("/invalid")
        assert response.status_code == 404
```

### Best Practices

#### 1. Test Naming
```python
# Good
def test_summarize_returns_valid_response():
    pass

# Bad
def test1():
    pass
```

#### 2. Arrange-Act-Assert Pattern
```python
def test_feature():
    # Arrange
    data = {"text": "test"}
    
    # Act
    response = client.post("/endpoint", json=data)
    
    # Assert
    assert response.status_code == 200
```

#### 3. Use Fixtures
```python
@pytest.fixture
def sample_text():
    return "Machine learning is a subset of AI."

def test_with_fixture(sample_text):
    response = client.post("/summarize", json={"text": sample_text})
    assert response.status_code == 200
```

#### 4. Test Edge Cases
```python
def test_empty_input():
    response = client.post("/summarize", json={"text": ""})
    assert response.status_code in [400, 422]

def test_very_long_input():
    long_text = "word " * 10000
    response = client.post("/summarize", json={"text": long_text})
    assert response.status_code in [200, 400]
```

#### 5. Use Markers
```python
@pytest.mark.slow
def test_slow_operation():
    pass

@pytest.mark.integration
def test_full_workflow():
    pass
```

---

## 🔄 CI/CD Integration

### GitHub Actions Workflow

The CI/CD pipeline automatically:
1. Runs tests on Python 3.9, 3.10, 3.11
2. Generates coverage reports
3. Runs linting (pylint, black, flake8)
4. Performs security scans (safety, bandit)
5. Uploads artifacts

### Triggering CI/CD

```bash
# Push to main or develop branch
git push origin main

# Create pull request
git checkout -b feature/new-feature
git push origin feature/new-feature
# Create PR on GitHub
```

### Viewing Results

1. Go to GitHub repository
2. Click "Actions" tab
3. View workflow runs
4. Download artifacts (coverage reports, test results)

---

## 🔧 Troubleshooting

### Common Issues

#### Issue: Tests Fail to Import Modules
```bash
# Solution: Add src to Python path
export PYTHONPATH="${PYTHONPATH}:${PWD}"
pytest
```

#### Issue: Model Loading Errors
```bash
# Solution: Ensure models are downloaded
python -c "from transformers import pipeline; pipeline('summarization', model='sshleifer/distilbart-cnn-12-6')"
```

#### Issue: API Connection Errors
```bash
# Solution: Ensure FastAPI server is not running
# Tests use TestClient which doesn't require running server
```

#### Issue: Slow Tests
```bash
# Solution: Run tests in parallel
pip install pytest-xdist
pytest -n auto
```

#### Issue: Coverage Not Generated
```bash
# Solution: Install pytest-cov
pip install pytest-cov
pytest --cov=src
```

### Debug Mode

```bash
# Run with debug output
pytest -vv --tb=long

# Run with print statements visible
pytest -s

# Run with pdb on failure
pytest --pdb
```

---

## 📝 Test Checklist

### Before Committing

- [ ] All tests pass locally
- [ ] Coverage is above 80%
- [ ] No linting errors
- [ ] New tests added for new features
- [ ] Edge cases tested
- [ ] Documentation updated

### Before Deploying

- [ ] All CI/CD checks pass
- [ ] Integration tests pass
- [ ] Performance tests pass
- [ ] Security scans clean
- [ ] Manual testing completed

---

## 🎯 Test Categories

### Unit Tests (test_models.py)
- Test individual AI models
- Test helper functions
- Test data processing
- **Run Time**: ~30 seconds

### API Tests (test_api.py)
- Test all endpoints
- Test request/response formats
- Test error handling
- **Run Time**: ~60 seconds

### Integration Tests (test_integration.py)
- Test complete workflows
- Test user journeys
- Test data consistency
- **Run Time**: ~90 seconds

### Performance Tests
- Test response times
- Test concurrent requests
- Test load handling
- **Run Time**: ~120 seconds

---

## 📊 Coverage Reports

### Generating Reports

```bash
# HTML report (most detailed)
pytest --cov=src --cov-report=html
open htmlcov/index.html

# Terminal report
pytest --cov=src --cov-report=term-missing

# XML report (for CI/CD)
pytest --cov=src --cov-report=xml

# JSON report
pytest --cov=src --cov-report=json
```

### Understanding Coverage

- **Green**: Well tested (>80%)
- **Yellow**: Needs attention (50-80%)
- **Red**: Poorly tested (<50%)

---

## 🚀 Quick Reference

### Most Used Commands

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific file
pytest tests/test_api.py

# Run in parallel
pytest -n auto

# Stop on first failure
pytest -x

# Verbose output
pytest -v

# Show print statements
pytest -s
```

### Test Markers

```bash
# Run unit tests only
pytest -m unit

# Run integration tests only
pytest -m integration

# Skip slow tests
pytest -m "not slow"

# Run API tests only
pytest -m api
```

---

## 📚 Additional Resources

### Documentation
- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Coverage.py](https://coverage.readthedocs.io/)

### Tools
- **pytest**: Testing framework
- **pytest-cov**: Coverage plugin
- **pytest-asyncio**: Async testing
- **pytest-xdist**: Parallel testing

---

## 🎉 Success Criteria

Tests are considered successful when:
- ✅ All tests pass
- ✅ Coverage > 80%
- ✅ No critical bugs
- ✅ Performance acceptable
- ✅ CI/CD pipeline green

---

**Last Updated**: January 2025  
**Version**: 1.0.0
