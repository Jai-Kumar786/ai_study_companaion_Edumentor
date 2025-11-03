# 🚀 Start API Server and Run Tests

## Quick Testing Guide

Follow these steps to test the Redis caching implementation:

---

## Step 1: Ensure Dependencies are Installed

```bash
pip install redis~=5.0.1
```

---

## Step 2: Ensure Docker Services are Running

```bash
# Check if PostgreSQL and Redis are running
docker ps

# If not running, start them
docker-compose up -d

# Verify both are healthy
docker ps | findstr "postgres redis"
```

Expected output:
```
edumentor-postgres   Up X minutes (healthy)
edumentor-redis      Up X minutes (healthy)
```

---

## Step 3: Start the API Server

### Option A: In Current Terminal (Foreground)
```bash
uvicorn src.main_v2:app --reload --port 8000
```

You should see:
```
✓ Repository pattern architecture initialized
✓ Database connection pool created
✓ Redis cache connected and ready
✓ Cached repositories enabled for Users, Sessions, Analytics
✓ API documentation available at /docs
```

**Keep this terminal open!**

### Option B: In Background (Windows)
```bash
start /B uvicorn src.main_v2:app --reload --port 8000
```

---

## Step 4: Run Tests (In New Terminal)

Open a **NEW terminal window** and run:

### Test 1: Quick Health Check
```bash
curl http://localhost:8000/health
```

Expected: Should show `"cache": "healthy"` and `"caching": true`

### Test 2: Cache Statistics
```bash
curl http://localhost:8000/cache/stats
```

Expected: Should show cache statistics with `"status": "connected"`

### Test 3: Run Full Test Suite
```bash
python test_redis_caching.py
```

Expected: All 5 tests should pass:
- ✅ Health Check
- ✅ Cache Stats
- ✅ User Caching (MISS then HIT)
- ✅ Cache Invalidation
- ✅ Cache Clear

---

## Step 5: Manual Testing (Optional)

### Create a User
```bash
curl -X POST "http://localhost:8000/api/v2/users/" ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"testuser\",\"email\":\"test@example.com\",\"password\":\"Test123!\",\"full_name\":\"Test User\"}"
```

### Get User (First Time - Cache MISS)
```bash
curl http://localhost:8000/api/v2/users/1
```

### Get User Again (Cache HIT - Should be faster!)
```bash
curl http://localhost:8000/api/v2/users/1
```

### Check Cache Stats
```bash
curl http://localhost:8000/cache/stats
```

You should see:
- `total_keys` increased
- `hit_rate` showing percentage

---

## Step 6: View API Documentation

Open in browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Try the endpoints interactively!

---

## Step 7: Monitor Redis (Optional)

### View Redis Keys
```bash
docker exec -it edumentor-redis redis-cli -a edumentor_redis_pass KEYS "edumentor:*"
```

### Monitor Redis Commands in Real-Time
```bash
docker exec -it edumentor-redis redis-cli -a edumentor_redis_pass MONITOR
```

Then make API calls and watch Redis activity!

---

## Troubleshooting

### Problem: "Connection refused" when testing
**Solution**: Make sure API server is running (Step 3)

### Problem: "Redis unavailable"
**Solution**: 
```bash
docker-compose restart redis
# Wait 5 seconds
docker ps | findstr redis
```

### Problem: "Database connection failed"
**Solution**:
```bash
docker-compose restart postgres
# Wait 10 seconds
docker ps | findstr postgres
```

### Problem: Port 8000 already in use
**Solution**:
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual number)
taskkill /PID <PID> /F

# Or use different port
uvicorn src.main_v2:app --reload --port 8001
```

---

## Expected Test Results

### ✅ All Tests Pass
```
🧪 REDIS CACHING - CRITICAL PATH TESTS
============================================================

✅ PASS - Health Check
✅ PASS - Cache Stats  
✅ PASS - User Caching
✅ PASS - Cache Invalidation
✅ PASS - Cache Clear

Results: 5/5 tests passed (100.0%)
🎉 ALL TESTS PASSED! Redis caching is working perfectly!
```

### Performance Improvements
- First GET: ~50ms (Cache MISS)
- Second GET: ~5ms (Cache HIT)
- **Speedup: 10x faster!** ⚡

---

## Next Steps After Testing

Once all tests pass:

1. ✅ **Redis Caching Verified** - Working perfectly!
2. 🎯 **Ready for Next Enhancement** - Choose from:
   - Soft Delete
   - Audit Logging
   - Rate Limiting
   - JWT Authentication
3. 🚀 **Continue 60-Day Plan** - Move to Week 2 Day 4-5

---

## Quick Commands Reference

```bash
# Start services
docker-compose up -d

# Start API
uvicorn src.main_v2:app --reload --port 8000

# Run tests
python test_redis_caching.py

# Check health
curl http://localhost:8000/health

# View cache stats
curl http://localhost:8000/cache/stats

# Clear cache
curl -X POST http://localhost:8000/cache/clear

# Stop services
docker-compose down
```

---

**Ready to test? Follow the steps above!** 🧪
