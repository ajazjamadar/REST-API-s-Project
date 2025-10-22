# PostgreSQL Database Migration Guide

## Database Configuration

Your Flask REST API is now configured to use **PostgreSQL** instead of SQLite.

### Database URLs

**External URL (for production deployment):**
```
postgresql://stores_rest_api_recording_fl3m_user:8WbYjdIcWidjJ15jGk5X3R5sEsRbpCxb@dpg-d3s84u6mcj7s73b0jing-a.oregon-postgres.render.com/stores_rest_api_recording_fl3m
```

**Internal URL (for internal network):**
```
postgresql://stores_rest_api_recording_fl3m_user:8WbYjdIcWidjJ15jGk5X3R5sEsRbpCxb@dpg-d3s84u6mcj7s73b0jing-a/stores_rest_api_recording_fl3m
```

---

## Setup Instructions

### 1. Environment Configuration

The `.env` file has been updated with the PostgreSQL database URL:

```bash
DATABASE_URL=postgresql://stores_rest_api_recording_fl3m_user:8WbYjdIcWidjJ15jGk5X3R5sEsRbpCxb@dpg-d3s84u6mcj7s73b0jing-a.oregon-postgres.render.com/stores_rest_api_recording_fl3m
```

### 2. Dependencies

Added `psycopg2-binary>=2.9.9` to `requirements.txt` for PostgreSQL support.

### 3. Database Migrations

Run migrations to create tables in PostgreSQL:

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Run migrations
flask db upgrade

# If you need to create a new migration (for schema changes)
flask db migrate -m "description of changes"
flask db upgrade
```

---

## Running with Docker

### Option 1: Using External PostgreSQL (Render.com)

This uses the PostgreSQL database hosted on Render.com:

```powershell
# Build and run
docker-compose up --build

# Run in detached mode (background)
docker-compose up -d --build

# View logs
docker-compose logs -f web

# Stop
docker-compose down
```

The app will connect to your Render.com PostgreSQL database automatically.

### Option 2: Using Local PostgreSQL (Docker)

If you want to use a local PostgreSQL database instead:

1. **Update `.env` to use local database:**
   ```bash
   DATABASE_URL=postgresql://postgres:postgres@db:5432/stores_db
   ```

2. **Run docker-compose:**
   ```powershell
   docker-compose up --build
   ```

This will start both Flask app and PostgreSQL containers.

---

## Database Initialization

### First Time Setup

After starting the containers, initialize the database:

```powershell
# Connect to the running container
docker exec -it py-web-1 /bin/sh

# Inside container, run migrations
flask db upgrade

# Create admin user (optional)
python create_admin.py

# Insert sample data (optional)
python insert_sample_data.py

# Exit container
exit
```

### Alternative: Run migrations from host

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Run migrations against PostgreSQL
flask db upgrade
```

---

## Docker Commands

### Build and Start
```powershell
docker-compose up --build
```

### Start in Background
```powershell
docker-compose up -d
```

### View Logs
```powershell
# All services
docker-compose logs -f

# Just web service
docker-compose logs -f web

# Just database
docker-compose logs -f db
```

### Stop Services
```powershell
docker-compose down
```

### Restart Services
```powershell
docker-compose restart
```

### Rebuild Without Cache
```powershell
docker-compose build --no-cache
docker-compose up
```

---

## Accessing the Application

Once running, access your API at:

- **API Base**: http://localhost:5000
- **Swagger UI**: http://localhost:5000/swagger-ui
- **Health Check**: http://localhost:5000/health

---

## Troubleshooting

### Database Connection Failed

If you see connection errors:

1. **Check if PostgreSQL is accessible:**
   ```powershell
   # Test connection
   psql "postgresql://stores_rest_api_recording_fl3m_user:8WbYjdIcWidjJ15jGk5X3R5sEsRbpCxb@dpg-d3s84u6mcj7s73b0jing-a.oregon-postgres.render.com/stores_rest_api_recording_fl3m"
   ```

2. **Verify DATABASE_URL in .env:**
   - Make sure it's using the external URL
   - Check for typos

3. **Check Render.com database status:**
   - Login to Render.com dashboard
   - Verify database is running
   - Check connection string

### Port Already in Use

```powershell
# Stop other services on port 5000
docker-compose down

# Or use a different port
# Edit docker-compose.yml: "8080:5000"
```

### Migration Issues

```powershell
# Reset migrations (caution: destroys data)
docker-compose down -v
flask db downgrade
flask db upgrade

# Or create fresh migration
rm -rf migrations/versions/*.py
flask db migrate -m "initial migration"
flask db upgrade
```

### Container Won't Start

```powershell
# Check logs
docker-compose logs web

# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

---

## Environment Variables

The `.env` file contains:

```bash
# Flask Configuration
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret-key

# Flask Environment
FLASK_ENV=production
FLASK_APP=app.py
FLASK_DEBUG=0

# Database (PostgreSQL)
DATABASE_URL=postgresql://...

# JWT Expiration
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=2592000

# API Configuration
API_TITLE=Stores REST API
API_VERSION=v1
```

---

## Production Deployment Checklist

✅ PostgreSQL database configured
✅ Environment variables set in `.env`
✅ `psycopg2-binary` installed
✅ Migrations ready
✅ Docker configuration updated
✅ Gunicorn configured in Dockerfile
✅ Port 5000 exposed

### Next Steps:

1. Run migrations: `flask db upgrade`
2. Create admin user: `python create_admin.py`
3. Test locally: `docker-compose up --build`
4. Deploy to production server

---

## Quick Start Commands

```powershell
# 1. Build and start with Docker
docker-compose up --build

# 2. In another terminal, run migrations
docker exec -it py-web-1 flask db upgrade

# 3. Access the API
start http://localhost:5000/swagger-ui

# 4. Stop when done
docker-compose down
```

---

## Notes

- ✅ Using external PostgreSQL on Render.com
- ✅ Database credentials are in `.env` (not committed to git)
- ✅ Docker Compose includes optional local PostgreSQL service
- ✅ Migrations will create all necessary tables
- ✅ App factory pattern supports multiple configurations
