# Installation & Setup Guide

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- PostgreSQL 15+
- Docker (optional)
- Git

### Environment Setup

#### 1. Clone Repository
```bash
git clone https://github.com/your-repo/talkbot-clean-architecture
cd talkbot-clean-architecture
```

#### 2. Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Environment Variables
Create `.env` file in project root:
```bash
# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5433/talkbot_db

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key-here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_HOURS=24

# Gemini AI Configuration
GEMINI_API_KEY=your-gemini-api-key-here

# Application Configuration
APP_NAME=TalkBot Clean Architecture
APP_VERSION=2.0.0
DEBUG=True
```

---

## 🐘 Database Setup

### Option 1: Docker PostgreSQL (Recommended)
```bash
# Start PostgreSQL container
docker run --name talkbot-postgres \
  -e POSTGRES_DB=talkbot_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=password \
  -p 5433:5432 \
  -d postgres:15

# Verify connection
docker exec talkbot-postgres pg_isready -U postgres
```

### Option 2: Local PostgreSQL Installation
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install postgresql postgresql-contrib

# macOS (using Homebrew)
brew install postgresql
brew services start postgresql

# Create database
sudo -u postgres createdb talkbot_db
```

### Database Configuration
```bash
# Connect to PostgreSQL
psql -h localhost -p 5433 -U postgres -d talkbot_db

# Create user (optional)
CREATE USER talkbot_user WITH PASSWORD 'talkbot_password';
GRANT ALL PRIVILEGES ON DATABASE talkbot_db TO talkbot_user;
```

---

## 🏃‍♂️ Running the Application

### Development Mode
```bash
# Activate virtual environment
source venv/bin/activate

# Run application
python -m app.main_clean

# Application will start on http://localhost:8001
```

### Production Mode
```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn app.main_clean:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8001 \
  --access-logfile - \
  --error-logfile -
```

### Verify Installation
```bash
# Check API health
curl http://localhost:8001/health

# Check API documentation
open http://localhost:8001/docs
```

---

## 🐳 Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8001

# Run application
CMD ["uvicorn", "app.main_clean:app", "--host", "0.0.0.0", "--port", "8001"]
```

### Docker Compose
```yaml
version: '3.8'

services:
  talkbot-api:
    build: .
    ports:
      - "8001:8001"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/talkbot_db
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
    depends_on:
      - db
    volumes:
      - ./uploads:/app/uploads

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=talkbot_db
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5433:5432"

volumes:
  postgres_data:
```

### Run with Docker Compose
```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f talkbot-api

# Stop services
docker-compose down
```

---

## ⚙️ Configuration

### Application Settings
```python
# app/infrastructure/config/settings.py
from pydantic import BaseSettings

class Settings(BaseSettings):
    app_name: str = "TalkBot Clean Architecture"
    app_version: str = "2.0.0"
    debug: bool = False
    
    # Database
    database_url: str
    
    # JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_hours: int = 24
    
    # Gemini AI
    gemini_api_key: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### Logging Configuration
```python
# app/infrastructure/config/logging.py
import logging
from logging.config import dictConfig

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(module)s - %(funcName)s - %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "INFO",
            "formatter": "default",
            "stream": "ext://sys.stdout",
        },
        "file": {
            "class": "logging.FileHandler",
            "level": "DEBUG",
            "formatter": "detailed",
            "filename": "logs/talkbot.log",
        },
    },
    "loggers": {
        "talkbot": {
            "level": "DEBUG",
            "handlers": ["console", "file"],
            "propagate": False,
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["console"],
    },
}

dictConfig(LOGGING_CONFIG)
```

---

## 🔧 Development Tools

### Code Quality Tools
```bash
# Install development dependencies
pip install black isort flake8 mypy pytest

# Format code
black app/
isort app/

# Lint code
flake8 app/

# Type checking
mypy app/

# Run tests
pytest tests/
```

### Pre-commit Hooks
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.1.0
    hooks:
      - id: black
        language_version: python3.12

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort

  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.0.1
    hooks:
      - id: mypy
```

### Install Pre-commit
```bash
pip install pre-commit
pre-commit install
```

---

## 🧪 Testing Setup

### Test Configuration
```python
# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main_clean import app
from app.infrastructure.database.models import Base
from app.infrastructure.dependencies import get_unit_of_work

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_unit_of_work] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
```

### Sample Test
```python
# tests/test_auth.py
def test_register_user(client):
    response = client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"

def test_login_user(client):
    # First register
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com", 
        "password": "testpass123"
    })
    
    # Then login
    response = client.post("/auth/login", json={
        "username": "testuser",
        "password": "testpass123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
```

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

---

## 🚀 Production Deployment

### Environment Preparation
```bash
# Production environment variables
export DATABASE_URL="postgresql://user:pass@prod-db:5432/talkbot_db"
export GEMINI_API_KEY="your-production-gemini-key"
export JWT_SECRET_KEY="your-super-secure-production-key"
export DEBUG=False
```

### Systemd Service (Linux)
```ini
# /etc/systemd/system/talkbot.service
[Unit]
Description=TalkBot Clean Architecture API
After=network.target

[Service]
Type=exec
User=talkbot
Group=talkbot
WorkingDirectory=/opt/talkbot
Environment=PATH=/opt/talkbot/venv/bin
EnvironmentFile=/opt/talkbot/.env
ExecStart=/opt/talkbot/venv/bin/gunicorn app.main_clean:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8001
Restart=always

[Install]
WantedBy=multi-user.target
```

### Nginx Configuration
```nginx
# /etc/nginx/sites-available/talkbot
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### SSL with Let's Encrypt
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

---

## 📊 Monitoring & Maintenance

### Health Checks
```python
# app/presentation/api/health.py
@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0",
        "database": await check_database_connection(),
        "gemini_api": await check_gemini_api()
    }
```

### Log Monitoring
```bash
# View application logs
tail -f logs/talkbot.log

# Monitor with journalctl (systemd)
journalctl -u talkbot -f

# Log rotation
sudo logrotate /etc/logrotate.d/talkbot
```

### Database Maintenance
```bash
# Backup database
pg_dump -h localhost -U postgres talkbot_db > backup_$(date +%Y%m%d).sql

# Restore database
psql -h localhost -U postgres talkbot_db < backup_20260131.sql

# Vacuum and analyze
psql -h localhost -U postgres -d talkbot_db -c "VACUUM ANALYZE;"
```

---

## 🔍 Troubleshooting

### Common Issues

#### Database Connection Error
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check connection
psql -h localhost -p 5433 -U postgres -d talkbot_db

# Check logs
sudo journalctl -u postgresql
```

#### Port Already in Use
```bash
# Find process using port
sudo lsof -i :8001

# Kill process
sudo kill -9 <PID>

# Use different port
uvicorn app.main_clean:app --port 8002
```

#### Import Errors
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Check virtual environment
which python
```

### Performance Issues
```bash
# Monitor system resources
htop

# Check database performance
psql -d talkbot_db -c "SELECT * FROM pg_stat_activity;"

# Profile application
python -m cProfile -o profile.stats app/main_clean.py
```

### Debug Mode
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# FastAPI debug mode
app = FastAPI(debug=True)
```
