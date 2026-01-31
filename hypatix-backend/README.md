# Hypatix.AI Backend

Enterprise-grade FastAPI microservices backend for AI-powered business solutions.

## Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   API Gateway   │────│  Load Balancer  │────│   Web Client    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │
    ┌────┴────┐
    │ Services │
    └────┬────┘
         │
┌────────┼────────┐
│        │        │
▼        ▼        ▼
Auth   Core AI   Analytics
Service Service  Service
```

## Services

- **API Gateway**: Request routing, rate limiting, authentication
- **Auth Service**: User management, JWT tokens, permissions
- **Core AI Service**: ML models, predictions, data processing
- **Analytics Service**: Metrics, reporting, business intelligence
- **CRM Service**: Customer 360°, churn risk, sales forecasting
- **Knowledge Base**: RAG system, document processing
- **Audio Audit**: Audio processing pipeline, compliance checking
- **Audit Service**: Immutable request logging
- **Notification Service**: Email, SMS, push notifications
- **File Service**: Document upload, storage, processing

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL + Redis
- **Message Queue**: RabbitMQ
- **Containerization**: Docker + Docker Compose
- **API Documentation**: OpenAPI/Swagger
- **Monitoring**: Prometheus + Grafana

## Quick Start

```bash
# Clone and setup
git clone <repo>
cd hypatix-backend

# Start all services
docker-compose up -d

# Access API docs
open http://localhost:8000/docs
```

## Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run single service
cd services/auth
uvicorn main:app --reload --port 8001

# Run tests
pytest tests/
```
