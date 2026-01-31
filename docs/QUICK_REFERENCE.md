# TalkBot Clean Architecture - Quick Reference

## 🚀 Quick Commands

### Development
```bash
# Start development server
source venv/bin/activate
python -m app.main_clean

# Run tests
pytest

# Format code
black app/ && isort app/

# Type check
mypy app/
```

### Database
```bash
# Start PostgreSQL
docker run --name talkbot-postgres -e POSTGRES_DB=talkbot_db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=password -p 5433:5432 -d postgres:15

# Connect to database
psql -h localhost -p 5433 -U postgres -d talkbot_db
```

### API Testing
```bash
# Health check
curl http://localhost:8001/health

# Register user
curl -X POST http://localhost:8001/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"password123"}'

# Login
curl -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"password123"}'
```

---

## 📡 API Endpoints Summary

### Authentication
- `POST /auth/register` - Register user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user

### Customer Management
- `POST /customers/` - Create customer
- `GET /customers/` - List customers
- `GET /customers/{id}` - Get customer
- `PUT /customers/{id}` - Update customer

### Voice Calls
- `POST /voice-call/schedule` - Schedule call
- `GET /voice-call/schedules` - List schedules
- `POST /voice-call/schedules/{id}/execute` - Execute call
- `GET /voice-call/pending-calls` - Get pending calls

### Audio Processing
- `POST /audio-processing/upload` - Upload audio
- `GET /audio-processing/jobs` - List jobs
- `GET /audio-processing/jobs/{id}` - Get job details

### Dictionary
- `POST /dictionary/dictionaries` - Create dictionary
- `GET /dictionary/dictionaries` - List dictionaries
- `POST /dictionary/entries` - Add word entry
- `GET /dictionary/dictionaries/{id}/entries` - List entries

### RAG Knowledge
- `POST /rag/knowledge-bases` - Create KB
- `POST /rag/documents/upload` - Upload document
- `POST /rag/query` - RAG query
- `GET /rag/stats` - Statistics

### CRM
- `POST /crm/customers` - Create CRM customer
- `GET /crm/customers` - List CRM customers
- `POST /crm/interactions` - Create interaction
- `POST /crm/opportunities` - Create opportunity
- `GET /crm/analytics/dashboard` - Dashboard

---

## 🏗️ Architecture Layers

### Core Layer
```
app/core/
├── entities/          # Business objects
├── use_cases/         # Business logic
└── interfaces/        # Abstract contracts
```

### Infrastructure Layer
```
app/infrastructure/
├── database/          # Data persistence
├── external/          # External services
└── dependencies.py    # DI container
```

### Presentation Layer
```
app/presentation/
├── api/              # HTTP controllers
└── schemas/          # Request/response models
```

---

## 🔧 Environment Variables

```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5433/talkbot_db

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_HOURS=24

# Gemini AI
GEMINI_API_KEY=your-gemini-api-key

# Application
APP_NAME=TalkBot Clean Architecture
DEBUG=True
```

---

## 📊 Key Metrics

### Performance Targets
- API Response: < 200ms
- Database Query: < 50ms
- Audio Processing: < 30s
- Concurrent Users: 100+

### Quality Metrics
- Test Coverage: 80%+
- Code Quality: A grade
- Security Score: 95%+
- Documentation: Complete

---

## 🔍 Troubleshooting

### Common Issues
1. **Port in use**: Change port in main_clean.py
2. **Database connection**: Check PostgreSQL status
3. **Import errors**: Verify virtual environment
4. **Permission denied**: Check file permissions

### Debug Commands
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Verify dependencies
pip list

# Test database connection
python -c "from app.infrastructure.dependencies import engine; print(engine.execute('SELECT 1').scalar())"
```

---

## 📚 Documentation Links

- **[Complete Documentation Index](INDEX.md)** - Full documentation overview
- **[API Reference](API_REFERENCE.md)** - Detailed API documentation
- **[Database Schema](DATABASE_SCHEMA.md)** - Database structure
- **[Installation Guide](INSTALLATION.md)** - Setup instructions
- **[Development Guide](DEVELOPMENT_GUIDE.md)** - Development practices
- **[Testing Guide](TESTING_GUIDE.md)** - Testing strategies

---

**🎯 Ready to build amazing AI-powered customer service solutions!**
