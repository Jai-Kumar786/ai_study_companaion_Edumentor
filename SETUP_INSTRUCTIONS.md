# Database Setup Instructions - Week 2, Day 1

**Quick setup guide for PostgreSQL database with Docker**

---

## 🚀 Quick Start (5 minutes)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

Expected output:
```
Successfully installed sqlalchemy-2.0.23 psycopg2-binary-2.9.9 alembic-1.13.1 python-dotenv-1.0.0 pydantic-settings-2.0.0
```

---

### Step 2: Start PostgreSQL with Docker

**Option A: Using Docker Compose (Recommended)**

```bash
# Start PostgreSQL
docker-compose up -d postgres

# Check if running
docker-compose ps
```

Expected output:
```
NAME                  STATUS              PORTS
edumentor-postgres    Up 10 seconds       0.0.0.0:5432->5432/tcp
```

**Option B: Using Docker Run**

```bash
docker run --name edumentor-postgres \
  -e POSTGRES_DB=edumentor \
  -e POSTGRES_USER=edumentor_user \
  -e POSTGRES_PASSWORD=edumentor_pass \
  -p 5432:5432 \
  -d postgres:14-alpine
```

---

### Step 3: Create .env File

```bash
# Copy example file
cp .env.example .env

# The default values should work with Docker setup
# No changes needed unless you modified docker-compose.yml
```

---

### Step 4: Initialize Database

```bash
python scripts/init_database.py
```

Expected output:
```
================================================================================
DATABASE INITIALIZATION
================================================================================

Step 1: Checking database connection...
✅ Database connection successful!

Step 2: Database information...
  connected: True
  url: localhost:5432/edumentor
  version: PostgreSQL 14.x

Step 3: Creating database tables...
✅ All tables created successfully!

Created tables:
  ✓ users
  ✓ study_sessions
  ✓ user_analytics
  ✓ content
  ✓ questions
  ✓ user_interactions

Step 4: Verifying tables...
  ✓ users
  ✓ study_sessions
  ✓ user_analytics
  ✓ content
  ✓ questions
  ✓ user_interactions

✅ All tables verified successfully!

================================================================================
DATABASE INITIALIZATION COMPLETE!
================================================================================
```

---

## ✅ Verification Checklist

Run these commands to verify everything works:

### 1. Check Docker Container
```bash
docker ps | grep postgres
```
Should show: `edumentor-postgres` running

### 2. Check Database Connection
```bash
docker exec -it edumentor-postgres psql -U edumentor_user -d edumentor -c "SELECT version();"
```
Should show: PostgreSQL version

### 3. List Tables
```bash
docker exec -it edumentor-postgres psql -U edumentor_user -d edumentor -c "\dt"
```
Should show: 6 tables (users, study_sessions, user_analytics, content, questions, user_interactions)

### 4. Check Table Structure
```bash
docker exec -it edumentor-postgres psql -U edumentor_user -d edumentor -c "\d users"
```
Should show: User table structure with all columns

---

## 🧪 Quick Test Script

Create and run this test:

```bash
# Create test file
cat > test_db_connection.py << 'EOF'
import sys
sys.path.insert(0, '.')

from src.database.database import check_db_connection, get_db_info

print("Testing database connection...")
if check_db_connection():
    print("✅ Connection successful!")
    info = get_db_info()
    print("\nDatabase Info:")
    for key, value in info.items():
        print(f"  {key}: {value}")
else:
    print("❌ Connection failed!")
    sys.exit(1)
EOF

# Run test
python test_db_connection.py
```

Expected output:
```
Testing database connection...
✅ Connection successful!

Database Info:
  connected: True
  url: localhost:5432/edumentor
  version: PostgreSQL 14.x
  pool_size: 5
  max_overflow: 10
```

---

## 🔧 Troubleshooting

### Issue: "Connection refused"

**Solution:**
```bash
# Check if Docker is running
docker ps

# Check PostgreSQL logs
docker logs edumentor-postgres

# Restart container
docker-compose restart postgres
```

### Issue: "Database does not exist"

**Solution:**
```bash
# Recreate database
docker exec -it edumentor-postgres psql -U postgres -c "DROP DATABASE IF EXISTS edumentor;"
docker exec -it edumentor-postgres psql -U postgres -c "CREATE DATABASE edumentor;"
docker exec -it edumentor-postgres psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE edumentor TO edumentor_user;"

# Re-run initialization
python scripts/init_database.py
```

### Issue: "Module not found"

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: "Port 5432 already in use"

**Solution:**
```bash
# Check what's using port 5432
# Windows:
netstat -ano | findstr :5432

# Linux/Mac:
lsof -i :5432

# Stop existing PostgreSQL or change port in docker-compose.yml
```

---

## 🎯 Success Criteria

You've successfully completed Day 1 setup when:

- [x] ✅ Dependencies installed
- [x] ✅ PostgreSQL running in Docker
- [x] ✅ Database connection works
- [x] ✅ All 6 tables created
- [x] ✅ Tables verified
- [x] ✅ No errors in initialization

---

## 🧹 Cleanup (Optional)

To stop and remove everything:

```bash
# Stop containers
docker-compose down

# Remove volumes (deletes all data)
docker-compose down -v

# Remove everything including images
docker-compose down -v --rmi all
```

---

## 📊 What's Next?

After successful setup:

1. ✅ **Day 1 Complete** - Database models and setup done
2. 🔄 **Day 2 Next** - Implement CRUD operations
3. ⏳ **Day 3 After** - API integration and testing

---

## 🆘 Need Help?

### Check Logs
```bash
# PostgreSQL logs
docker logs edumentor-postgres

# Follow logs in real-time
docker logs -f edumentor-postgres
```

### Access Database Directly
```bash
# Using psql
docker exec -it edumentor-postgres psql -U edumentor_user -d edumentor

# Common commands:
# \dt          - List tables
# \d users     - Describe users table
# \q           - Quit
```

### Use pgAdmin (Optional)
```bash
# Start pgAdmin
docker-compose up -d pgadmin

# Access at: http://localhost:5050
# Email: admin@edumentor.com
# Password: admin

# Add server:
# Host: postgres
# Port: 5432
# Database: edumentor
# Username: edumentor_user
# Password: edumentor_pass
```

---

**Status:** Ready for testing! 🚀  
**Time Required:** ~15 minutes  
**Difficulty:** Easy ⭐
