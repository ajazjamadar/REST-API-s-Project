# PostgreSQL Setup Guide - Local Development & Production

## Overview

This project now supports **PostgreSQL in both local development and production environments**:

- **Local Development**: PostgreSQL runs in a Docker container alongside your Flask app
- **Production**: Uses external PostgreSQL (Render.com or any hosted PostgreSQL)

## 📁 Environment Files

### `.env.local` - Local Development
- Uses local PostgreSQL container
- `DATABASE_URL=postgresql://postgres:postgres@db:5432/stores_db`
- Debug mode enabled
- Development settings

### `.env.production` - Production Deployment
- Uses external PostgreSQL (Render.com)
- Production database URL
- Debug mode disabled
- Production optimizations

### `.env.example` - Template
- Copy this to create your own environment files
- Never commit actual `.env` files to git

## 🚀 Quick Start

### Local Development with PostgreSQL

1. **Start PostgreSQL and Flask App:**
   ```powershell
   docker-compose up --build
   ```

2. **Initialize Database:**
   ```powershell
   # Create tables
   docker exec -it py-web-local flask db upgrade
   
   # (Optional) Create admin user
   docker exec -it py-web-local python create_admin.py
   
   # (Optional) Insert sample data
   docker exec -it py-web-local python insert_sample_data.py
   ```

3. **Access the API:**
   - API: http://localhost:5000
   - Swagger UI: http://localhost:5000/swagger-ui
   - Health Check: http://localhost:5000/health

4. **View Logs:**
   ```powershell
   # Flask app logs
   docker logs -f py-web-local
   
   # PostgreSQL logs
   docker logs -f py-postgres-local
   ```

5. **Stop Everything:**
   ```powershell
   docker-compose down
   ```

6. **Stop and Remove Data:**
   ```powershell
   docker-compose down -v  # -v removes volumes (deletes database data)
   ```

### Production Deployment

1. **Start Production App:**
   ```powershell
   docker-compose -f docker-compose.prod.yml up --build -d
   ```

2. **Initialize Production Database:**
   ```powershell
   docker exec -it py-web-prod flask db upgrade
   ```

3. **View Production Logs:**
   ```powershell
   docker logs -f py-web-prod
   ```

4. **Stop Production:**
   ```powershell
   docker-compose -f docker-compose.prod.yml down
   ```

## 🗄️ Database Management

### Connect to Local PostgreSQL

**Using Docker:**
```powershell
docker exec -it py-postgres-local psql -U postgres -d stores_db
```

**Using psql (if installed locally):**
```powershell
psql -h localhost -U postgres -d stores_db
```
Password: `postgres`

### Common PostgreSQL Commands

Inside psql:
```sql
-- List all tables
\dt

-- View table structure
\d stores
\d items
\d tags
\d users

-- View all users
SELECT * FROM users;

-- View all stores
SELECT * FROM stores;

-- Exit psql
\q
```

### Database Migrations

```powershell
# Create a new migration
docker exec -it py-web-local flask db migrate -m "Description of changes"

# Apply migrations
docker exec -it py-web-local flask db upgrade

# Rollback one migration
docker exec -it py-web-local flask db downgrade

# View migration history
docker exec -it py-web-local flask db history
```

## 🔄 Switching Between Environments

### Switch to Local Development

1. Stop any running containers:
   ```powershell
   docker-compose down
   docker-compose -f docker-compose.prod.yml down
   ```

2. Start local environment:
   ```powershell
   docker-compose up --build
   ```

### Switch to Production

1. Stop any running containers:
   ```powershell
   docker-compose down
   docker-compose -f docker-compose.prod.yml down
   ```

2. Start production environment:
   ```powershell
   docker-compose -f docker-compose.prod.yml up --build -d
   ```

## 🔧 Configuration Details

### docker-compose.yml (Local Development)

```yaml
services:
  db:                         # PostgreSQL container
    image: postgres:15-alpine
    ports: 5432:5432
    volumes: postgres_data    # Persistent storage
    
  web:                        # Flask app
    depends_on: db            # Waits for database
    env_file: .env.local      # Uses local config
```

### docker-compose.prod.yml (Production)

```yaml
services:
  web:                        # Flask app only
    env_file: .env.production # Uses production config
    # No database service - uses external PostgreSQL
```

## 🛠️ Troubleshooting

### Database Connection Issues (Local)

1. **Check if PostgreSQL is running:**
   ```powershell
   docker ps
   ```
   Should show `py-postgres-local` and `py-web-local`

2. **Check PostgreSQL health:**
   ```powershell
   docker exec -it py-postgres-local pg_isready -U postgres
   ```

3. **View PostgreSQL logs:**
   ```powershell
   docker logs py-postgres-local
   ```

4. **Restart containers:**
   ```powershell
   docker-compose restart
   ```

### Port Already in Use

If port 5432 (PostgreSQL) or 5000 (Flask) is already in use:

```powershell
# Find process using port
netstat -ano | findstr :5432
netstat -ano | findstr :5000

# Kill process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

Or change the port in `docker-compose.yml`:
```yaml
ports:
  - "5433:5432"  # Change host port to 5433
```

### Database Doesn't Persist

If your data disappears after restart:
- Make sure you're not using `docker-compose down -v` (the `-v` flag removes volumes)
- Use `docker-compose down` to keep data

### Connection Refused Error

If you get "connection refused" from Flask to PostgreSQL:
1. Wait 10 seconds after `docker-compose up` for database to initialize
2. Check database health: `docker exec -it py-postgres-local pg_isready -U postgres`
3. Restart: `docker-compose restart web`

## 📊 Backup & Restore

### Backup Local Database

```powershell
# Create backup
docker exec -it py-postgres-local pg_dump -U postgres stores_db > backup.sql

# Or with timestamp
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
docker exec -it py-postgres-local pg_dump -U postgres stores_db > "backup_$timestamp.sql"
```

### Restore Database

```powershell
# Restore from backup
Get-Content backup.sql | docker exec -i py-postgres-local psql -U postgres -d stores_db
```

### Export/Import Data

```powershell
# Export specific table
docker exec -it py-postgres-local pg_dump -U postgres -d stores_db -t users > users_backup.sql

# Import
Get-Content users_backup.sql | docker exec -i py-postgres-local psql -U postgres -d stores_db
```

## 🎯 Best Practices

### Development Workflow

1. ✅ Use `docker-compose up` for local development
2. ✅ Make changes to code (files sync automatically)
3. ✅ Test with local PostgreSQL
4. ✅ Create migrations: `flask db migrate`
5. ✅ Apply migrations: `flask db upgrade`
6. ✅ Commit code and migrations to git
7. ✅ Deploy to production with `docker-compose.prod.yml`

### Database Migrations

1. ✅ **Always** create migrations after model changes
2. ✅ Test migrations in local environment first
3. ✅ Review migration files before committing
4. ✅ Apply migrations to production carefully
5. ✅ Backup production database before major migrations

### Security

1. ✅ Never commit `.env.local` or `.env.production` to git
2. ✅ Use strong passwords for production
3. ✅ Rotate SECRET_KEY and JWT_SECRET_KEY regularly
4. ✅ Use environment-specific configurations
5. ✅ Keep production database credentials secure

## 📦 Docker Volumes

### View Volumes
```powershell
docker volume ls
```

### Inspect Volume
```powershell
docker volume inspect py_postgres_data
```

### Remove Volume (DANGER: Deletes all data!)
```powershell
docker volume rm py_postgres_data
```

### Backup Volume
```powershell
docker run --rm -v py_postgres_data:/data -v ${PWD}:/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .
```

## 🔍 Monitoring

### Check Container Status
```powershell
docker ps -a
docker stats  # Real-time stats
```

### Check Database Size
```powershell
docker exec -it py-postgres-local psql -U postgres -d stores_db -c "SELECT pg_size_pretty(pg_database_size('stores_db'));"
```

### Check Table Sizes
```powershell
docker exec -it py-postgres-local psql -U postgres -d stores_db -c "SELECT tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size FROM pg_tables WHERE schemaname = 'public' ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;"
```

## 🚀 Performance Tuning

### For Production PostgreSQL

Add to `.env.production`:
```bash
# Connection pooling
SQLALCHEMY_ENGINE_OPTIONS='{"pool_size": 10, "max_overflow": 20, "pool_pre_ping": True}'
```

### For Local Development

Adjust PostgreSQL container resources in `docker-compose.yml`:
```yaml
db:
  image: postgres:15-alpine
  deploy:
    resources:
      limits:
        memory: 512M
      reservations:
        memory: 256M
```

## 📝 Summary

| Environment | Command | Database | Config File |
|-------------|---------|----------|-------------|
| **Local Dev** | `docker-compose up` | Local PostgreSQL container | `.env.local` |
| **Production** | `docker-compose -f docker-compose.prod.yml up` | Render.com PostgreSQL | `.env.production` |

Your project is now fully configured for PostgreSQL in both environments! 🎉
