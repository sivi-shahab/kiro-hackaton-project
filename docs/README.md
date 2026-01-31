# TalkBot Clean Architecture - Complete Documentation

## 📋 Table of Contents
1. [System Overview](#system-overview)
2. [Clean Architecture Design](#clean-architecture-design)
3. [API Reference](#api-reference)
4. [Database Schema](#database-schema)
5. [Installation & Setup](#installation--setup)
6. [Development Guide](#development-guide)
7. [Deployment](#deployment)
8. [Testing](#testing)

---

## 🏗️ System Overview

### Project Description
TalkBot adalah sistem AI-powered customer service automation yang dibangun menggunakan Clean Architecture principles. Sistem ini mengintegrasikan voice call management, real-time transcription, dan intelligent conversation processing menggunakan Gemini AI.

### Key Features
- **🤖 AI-Powered Voice Calls** - Automated calling dengan Gemini transcription
- **📡 Real-time Monitoring** - Live conversation tracking
- **🧠 Intelligent Processing** - Context-aware audio enhancement
- **📚 Knowledge Management** - RAG system dengan dictionary integration
- **🛡️ Compliance Ready** - BI/OJK regulatory compliance checking
- **🔒 Data Protection** - Automatic PII detection & redaction
- **👥 CRM Integration** - Customer relationship management
- **📊 Analytics Dashboard** - Comprehensive reporting system

### Technology Stack
- **Backend Framework**: FastAPI (Python 3.12)
- **Database**: PostgreSQL 15
- **AI Engine**: Google Gemini 1.5 Pro
- **Authentication**: JWT tokens
- **Architecture**: Clean Architecture
- **API Documentation**: OpenAPI/Swagger
- **Containerization**: Docker

---

## 🏛️ Clean Architecture Design

### Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Controllers │  │   Schemas   │  │   Error Handlers    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Core Layer                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  Entities   │  │ Use Cases   │  │    Interfaces       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                 Infrastructure Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │Repositories │  │   External  │  │    Dependencies     │  │
│  │             │  │  Services   │  │                     │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Directory Structure
```
app/
├── core/                    # Enterprise Business Rules
│   ├── entities/           # Business entities
│   ├── use_cases/          # Application business rules
│   └── interfaces/         # Abstract interfaces
├── infrastructure/         # Frameworks & Drivers
│   ├── database/          # Database implementations
│   ├── external/          # External service integrations
│   └── dependencies.py    # Dependency injection
├── presentation/          # Interface Adapters
│   ├── api/              # REST API controllers
│   └── schemas/          # Request/Response models
├── shared/               # Cross-cutting concerns
│   └── exceptions/       # Custom exceptions
└── main_clean.py         # Application entry point
```

### Dependency Flow
- **Presentation Layer** depends on **Core Layer**
- **Infrastructure Layer** implements **Core Layer** interfaces
- **Core Layer** is independent (no external dependencies)
- Dependencies flow inward (Dependency Inversion Principle)

---

## 📡 API Reference

### Base URL
```
http://localhost:8001
```

### Authentication
All protected endpoints require JWT token in header:
```
Authorization: Bearer <jwt_token>
```

### Response Format
```json
{
  "data": {},
  "message": "Success",
  "status": "success"
}
```

### Error Format
```json
{
  "error": "ValidationError",
  "message": "Invalid input data",
  "details": {}
}
```
