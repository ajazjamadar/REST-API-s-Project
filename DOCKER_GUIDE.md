# Docker Deployment Guide

## Running the Flask REST API with Docker

This guide shows you how to build and run the Flask REST API using Docker locally.

---

## Prerequisites

- Docker Desktop installed on your machine
- Git (to clone the repository)
- Basic understanding of command line/terminal

### Install Docker Desktop

1. **Windows/Mac**: Download from [https://www.docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop)
2. Install and start Docker Desktop
3. Verify installation:
   ```bash
   docker --version
   docker-compose --version
   ```

---

## Quick Start

### Option 1: Using Docker Compose (Recommended)

1. **Navigate to project directory:**
   ```powershell
   cd C:\Users\ajaxj\OneDrive\Desktop\py
   ```

2. **Build and run with Docker Compose:**
   ```powershell
   docker-compose up --build
   ```

3. **Access the API:**
   - API: http://localhost:5000
   - Swagger UI: http://localhost:5000/swagger-ui
   - Health Check: http://localhost:5000/health

4. **Stop the container:**
   ```powershell
   # Press Ctrl+C, then:
   docker-compose down
   ```

---

### Option 2: Using Docker Commands

#### Step 1: Build the Docker Image

```powershell
# Build the image with a tag name
docker build -t flask-rest-api .
```

**What this does:**
- `-t flask-rest-api` - Tags the image with name "flask-rest-api"
- `.` - Uses Dockerfile in current directory

#### Step 2: Run the Container

```powershell
# Run in detached mode (background)
docker run -d -p 5000:5000 --name flask-api flask-rest-api
```

**Flags explained:**
- `-d` - Run in detached mode (background)
- `-p 5000:5000` - Map port 5000 (host:container)
- `--name flask-api` - Give container a name
- `flask-rest-api` - The image to use

#### Step 3: Verify It's Running

```powershell
# Check running containers
docker ps

# Check logs
docker logs flask-api

# Follow logs in real-time
docker logs -f flask-api
```

#### Step 4: Test the API

```powershell
# Health check
curl http://localhost:5000/health

# Or open in browser:
# http://localhost:5000/swagger-ui
```

---

## Common Docker Commands

### Container Management

```powershell
# List running containers
docker ps

# List all containers (including stopped)
docker ps -a

# Stop a container
docker stop flask-api

# Start a stopped container
docker start flask-api

# Restart a container
docker restart flask-api

# Remove a container
docker rm flask-api

# Remove a running container (force)
docker rm -f flask-api
```

### Image Management

```powershell
# List images
docker images

# Remove an image
docker rmi flask-rest-api

# Remove unused images
docker image prune
```

### Logs and Debugging

```powershell
# View logs
docker logs flask-api

# Follow logs (live)
docker logs -f flask-api

# View last 50 lines
docker logs --tail 50 flask-api

# Execute command in running container
docker exec -it flask-api /bin/sh

# Inspect container
docker inspect flask-api
```

---

## Environment Variables

### Using .env file (Recommended)

1. **Create `.env` file:**
   ```bash
   SECRET_KEY=your-secret-key-here
   JWT_SECRET_KEY=your-jwt-secret-key-here
   DATABASE_URL=sqlite:///data.db
   FLASK_ENV=production
   ```

2. **Run with .env file:**
   ```powershell
   docker run -d -p 5000:5000 --env-file .env --name flask-api flask-rest-api
   ```

### Using Command Line

```powershell
docker run -d -p 5000:5000 `
  -e SECRET_KEY=your-secret-key `
  -e JWT_SECRET_KEY=your-jwt-key `
  -e FLASK_ENV=production `
  --name flask-api flask-rest-api
```

---

## Volume Mounting (Persist Database)

To persist the SQLite database outside the container:

```powershell
# Create a volume
docker volume create flask-data

# Run with volume
docker run -d -p 5000:5000 `
  -v flask-data:/app/instance `
  --name flask-api flask-rest-api
```

Or mount a local directory:

```powershell
docker run -d -p 5000:5000 `
  -v ${PWD}/instance:/app/instance `
  --name flask-api flask-rest-api
```

---

## Docker Compose Configuration

### Basic docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=sqlite:///data.db
    volumes:
      - ./instance:/app/instance
    restart: unless-stopped
```

### Commands

```powershell
# Build and start
docker-compose up --build

# Start in background
docker-compose up -d

# Stop
docker-compose down

# View logs
docker-compose logs -f

# Rebuild
docker-compose build --no-cache
```

---

## Troubleshooting

### Port Already in Use

```powershell
# Check what's using port 5000
netstat -ano | findstr :5000

# Use a different port
docker run -d -p 8080:5000 --name flask-api flask-rest-api
# Access at: http://localhost:8080
```

### Container Won't Start

```powershell
# Check logs
docker logs flask-api

# Run in foreground to see errors
docker run -p 5000:5000 flask-rest-api
```

### Database Issues

```powershell
# Remove container and volume
docker rm -f flask-api
docker volume rm flask-data

# Rebuild and start fresh
docker-compose down -v
docker-compose up --build
```

### Permission Denied

```powershell
# On Windows, ensure Docker Desktop is running
# Right-click Docker Desktop icon -> Restart

# Run PowerShell as Administrator if needed
```

---

## Production Deployment Tips

### 1. Use Environment Variables

```powershell
# Never hardcode secrets in Dockerfile
# Use .env file or Docker secrets
docker run -d -p 5000:5000 --env-file .env.production flask-rest-api
```

### 2. Multi-stage Builds (Already in Dockerfile)

The Dockerfile uses multi-stage build to reduce image size:
- Build stage: Installs dependencies
- Runtime stage: Copies only needed files

### 3. Health Checks

Add to Dockerfile:
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:5000/health')"
```

### 4. Logging

```powershell
# Configure logging driver
docker run -d -p 5000:5000 \
  --log-driver json-file \
  --log-opt max-size=10m \
  --log-opt max-file=3 \
  flask-rest-api
```

---

## Testing Endpoints

Once the container is running:

### Health Check
```powershell
curl http://localhost:5000/health
```

### Register User
```powershell
curl -X POST http://localhost:5000/register `
  -H "Content-Type: application/json" `
  -d '{\"username\":\"testuser\",\"password\":\"testpass123\"}'
```

### Login
```powershell
curl -X POST http://localhost:5000/login `
  -H "Content-Type: application/json" `
  -d '{\"username\":\"testuser\",\"password\":\"testpass123\"}'
```

### Swagger UI
Open browser: http://localhost:5000/swagger-ui

---

## Complete Workflow Example

```powershell
# 1. Clone repository (if needed)
git clone https://github.com/ajazjamadar/REST-API-s-Project.git
cd REST-API-s-Project

# 2. Create .env file with secrets
echo "SECRET_KEY=your-secret-key" > .env
echo "JWT_SECRET_KEY=your-jwt-key" >> .env

# 3. Build image
docker build -t flask-rest-api .

# 4. Run container
docker run -d -p 5000:5000 --env-file .env --name flask-api flask-rest-api

# 5. Check logs
docker logs -f flask-api

# 6. Test API
curl http://localhost:5000/health

# 7. Open Swagger UI
start http://localhost:5000/swagger-ui

# 8. Stop and cleanup (when done)
docker stop flask-api
docker rm flask-api
```

---

## Summary

**Quickest way to run:**
```powershell
docker-compose up --build
```

**Manual Docker commands:**
```powershell
docker build -t flask-rest-api .
docker run -d -p 5000:5000 --name flask-api flask-rest-api
```

**Access your API:**
- Main API: http://localhost:5000
- Swagger Docs: http://localhost:5000/swagger-ui
- Health Check: http://localhost:5000/health

**Stop and cleanup:**
```powershell
docker stop flask-api
docker rm flask-api
```

---

## Need Help?

- Check logs: `docker logs flask-api`
- View running containers: `docker ps`
- Restart Docker Desktop if issues persist
- Ensure port 5000 is not in use by another application
