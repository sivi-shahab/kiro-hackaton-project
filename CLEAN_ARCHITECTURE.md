# TalkBot Clean Architecture Structure

## 📁 Project Structure
```
app/
├── core/                    # Enterprise Business Rules
│   ├── entities/           # Business entities
│   ├── use_cases/          # Application business rules
│   └── interfaces/         # Abstract interfaces
├── infrastructure/         # Frameworks & Drivers
│   ├── database/          # Database implementations
│   ├── external/          # External service integrations
│   └── config/            # Configuration
├── presentation/          # Interface Adapters
│   ├── api/              # REST API controllers
│   ├── websocket/        # WebSocket handlers
│   └── schemas/          # Request/Response models
└── shared/               # Shared utilities
    ├── exceptions/       # Custom exceptions
    ├── utils/           # Utility functions
    └── constants/       # Application constants
```

## 🏗️ Clean Architecture Layers

### 1. Core Layer (Business Logic)
- **Entities**: Pure business objects
- **Use Cases**: Application-specific business rules
- **Interfaces**: Abstract contracts

### 2. Infrastructure Layer (External Concerns)
- **Database**: Repository implementations
- **External Services**: Gemini AI, Twilio integrations
- **Configuration**: Settings and environment

### 3. Presentation Layer (Interface Adapters)
- **API Controllers**: HTTP request handlers
- **WebSocket Handlers**: Real-time communication
- **Schemas**: Data validation models

### 4. Shared Layer (Cross-cutting Concerns)
- **Exceptions**: Custom error handling
- **Utils**: Common utilities
- **Constants**: Application-wide constants

## 🔄 Dependency Flow
```
Presentation → Core ← Infrastructure
     ↓           ↓         ↓
   Schemas → Use Cases → Repositories
     ↓           ↓         ↓
Controllers → Entities → External Services
```

## 📋 Implementation Plan
1. Create core entities and interfaces
2. Implement use cases with business logic
3. Build infrastructure layer with repositories
4. Create presentation layer with controllers
5. Set up dependency injection
6. Add shared utilities and exceptions
