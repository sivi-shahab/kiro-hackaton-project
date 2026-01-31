# API Endpoints Documentation

## 🔐 Authentication Endpoints

### POST /auth/register
Register a new user account.

**Request Body:**
```json
{
  "username": "string",
  "email": "string", 
  "password": "string",
  "full_name": "string",
  "role": "user"
}
```

**Response:**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true,
  "created_at": "2026-01-31T07:00:00Z"
}
```

### POST /auth/login
Authenticate user and get JWT token.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "role": "user"
  }
}
```

### GET /auth/me
Get current authenticated user information.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true,
  "created_at": "2026-01-31T07:00:00Z"
}
```

---

## 👥 Customer Management Endpoints

### POST /customers/
Create a new customer.

**Request Body:**
```json
{
  "name": "string",
  "email": "string",
  "phone": "string",
  "address": "string",
  "customer_type": "individual"
}
```

**Response:**
```json
{
  "id": 1,
  "customer_code": "CUST000001",
  "name": "Jane Smith",
  "email": "jane@example.com",
  "phone": "+628123456789",
  "address": "Jakarta, Indonesia",
  "status": "active",
  "customer_type": "individual",
  "risk_level": "low",
  "created_at": "2026-01-31T07:00:00Z",
  "updated_at": "2026-01-31T07:00:00Z"
}
```

### GET /customers/
List customers with optional filtering.

**Query Parameters:**
- `status`: Filter by status (active, inactive)
- `customer_type`: Filter by type (individual, corporate)
- `search`: Search in name, email, phone
- `limit`: Maximum results (default: 50)
- `offset`: Pagination offset (default: 0)

**Response:**
```json
[
  {
    "id": 1,
    "customer_code": "CUST000001",
    "name": "Jane Smith",
    "email": "jane@example.com",
    "phone": "+628123456789",
    "status": "active",
    "customer_type": "individual",
    "risk_level": "low",
    "created_at": "2026-01-31T07:00:00Z"
  }
]
```

### GET /customers/{customer_id}
Get specific customer by ID.

**Response:**
```json
{
  "id": 1,
  "customer_code": "CUST000001",
  "name": "Jane Smith",
  "email": "jane@example.com",
  "phone": "+628123456789",
  "address": "Jakarta, Indonesia",
  "status": "active",
  "customer_type": "individual",
  "risk_level": "low",
  "created_at": "2026-01-31T07:00:00Z",
  "updated_at": "2026-01-31T07:00:00Z"
}
```

### PUT /customers/{customer_id}
Update customer information.

**Request Body:**
```json
{
  "name": "string",
  "email": "string",
  "phone": "string",
  "address": "string",
  "status": "active",
  "customer_type": "individual",
  "risk_level": "low"
}
```

---

## 📞 Voice Call Management Endpoints

### POST /voice-call/schedule
Schedule a new automated call.

**Request Body:**
```json
{
  "phone_number": "+628123456789",
  "scheduled_time": "2026-01-31T10:00:00Z",
  "customer_name": "Jane Smith",
  "call_type": "reminder",
  "script_template": "Hello, this is a reminder call...",
  "max_retries": 3
}
```

**Response:**
```json
{
  "id": 1,
  "phone_number": "+628123456789",
  "customer_name": "Jane Smith",
  "scheduled_time": "2026-01-31T10:00:00Z",
  "call_type": "reminder",
  "status": "scheduled",
  "retry_count": 0,
  "created_at": "2026-01-31T07:00:00Z"
}
```

### GET /voice-call/schedules
List scheduled calls.

**Query Parameters:**
- `status`: Filter by status (scheduled, completed, failed)
- `limit`: Maximum results (default: 50)

**Response:**
```json
[
  {
    "id": 1,
    "phone_number": "+628123456789",
    "customer_name": "Jane Smith",
    "scheduled_time": "2026-01-31T10:00:00Z",
    "call_type": "reminder",
    "status": "scheduled",
    "retry_count": 0,
    "created_at": "2026-01-31T07:00:00Z"
  }
]
```

### GET /voice-call/schedules/{schedule_id}
Get specific call schedule.

### POST /voice-call/schedules/{schedule_id}/execute
Execute a scheduled call immediately.

**Response:**
```json
{
  "message": "Call executed successfully",
  "data": {
    "success": true,
    "call_duration": 120,
    "status": "completed",
    "timestamp": "2026-01-31T07:00:00Z"
  }
}
```

### GET /voice-call/pending-calls
Get calls that should be executed now.

**Response:**
```json
[
  {
    "id": 1,
    "phone_number": "+628123456789",
    "customer_name": "Jane Smith",
    "scheduled_time": "2026-01-31T07:00:00Z",
    "call_type": "reminder"
  }
]
```

---

## 🎵 Audio Processing Endpoints

### POST /audio-processing/upload
Upload audio file for processing.

**Request Body:**
```json
{
  "filename": "recording.wav",
  "audio_base64": "UklGRiQAAABXQVZFZm10...",
  "metadata": {
    "customer_id": 1,
    "call_type": "support"
  }
}
```

**Response:**
```json
{
  "id": 1,
  "filename": "recording.wav",
  "file_size": 1024000,
  "status": "uploaded",
  "pipeline_stage": "preprocessing",
  "created_at": "2026-01-31T07:00:00Z"
}
```

### GET /audio-processing/jobs
List audio processing jobs.

**Query Parameters:**
- `status`: Filter by status (uploaded, processing, completed, failed)
- `limit`: Maximum results (default: 50)

### GET /audio-processing/jobs/{job_id}
Get specific processing job details.

**Response:**
```json
{
  "id": 1,
  "filename": "recording.wav",
  "file_size": 1024000,
  "status": "completed",
  "pipeline_stage": "synthesis",
  "transcription_text": "Selamat pagi, saya ingin membuka rekening baru.",
  "compliance_score": 85.5,
  "processing_time": 12.3,
  "created_at": "2026-01-31T07:00:00Z",
  "completed_at": "2026-01-31T07:00:15Z"
}
```

---

## 📚 Dictionary Management Endpoints

### POST /dictionary/dictionaries
Create a new dictionary.

**Request Body:**
```json
{
  "name": "Banking Terms",
  "description": "Common banking terminology",
  "category": "banking",
  "language": "id-ID",
  "priority": 3
}
```

### GET /dictionary/dictionaries
List dictionaries.

**Query Parameters:**
- `category`: Filter by category
- `language`: Filter by language
- `is_active`: Filter by active status

### POST /dictionary/entries
Add word entry to dictionary.

**Request Body:**
```json
{
  "dictionary_id": 1,
  "word": "rekening",
  "pronunciation": "re-ke-ning",
  "definition": "Account for storing money in bank",
  "context_tags": ["banking", "account"],
  "usage_examples": ["Saya ingin membuka rekening baru"],
  "synonyms": ["akun"],
  "common_mishears": ["rekeking", "rekering"],
  "word_type": "noun",
  "correction_weight": 2.0,
  "confidence_boost": 0.2
}
```

### GET /dictionary/dictionaries/{dict_id}/entries
List entries in dictionary.

**Query Parameters:**
- `word_type`: Filter by word type
- `search`: Search in words
- `limit`: Maximum results (default: 100)

---

## 🧠 RAG Knowledge Base Endpoints

### POST /rag/knowledge-bases
Create knowledge base.

**Request Body:**
```json
{
  "name": "Customer Service KB",
  "description": "Knowledge base for customer service",
  "embedding_model": "sentence-transformers",
  "chunk_size": 512,
  "chunk_overlap": 50
}
```

### GET /rag/knowledge-bases
List knowledge bases.

### POST /rag/documents/upload
Upload document to knowledge base.

**Request Body:**
```json
{
  "filename": "customer_guide.pdf",
  "file_content": "base64_encoded_content",
  "knowledge_base_id": 1,
  "metadata": {
    "category": "guidelines",
    "department": "customer_service"
  }
}
```

### GET /rag/documents
List documents.

### POST /rag/query
Perform RAG query for transcription enhancement.

**Request Body:**
```json
{
  "query_text": "saya mau buka rekening baru",
  "knowledge_base_id": 1,
  "query_type": "transcription_enhancement",
  "max_chunks": 5
}
```

**Response:**
```json
{
  "id": 1,
  "enhanced_result": "Saya ingin membuka rekening baru.",
  "confidence_score": 0.85,
  "retrieved_chunks": [
    {
      "chunk_id": 1,
      "similarity": 0.92
    }
  ]
}
```

### GET /rag/stats
Get RAG system statistics.

---

## 👔 CRM Endpoints

### POST /crm/customers
Create CRM customer (separate from main customers).

### GET /crm/customers
List CRM customers.

### GET /crm/customers/{customer_id}
Get CRM customer details.

### POST /crm/interactions
Create customer interaction record.

**Request Body:**
```json
{
  "customer_id": 1,
  "interaction_type": "call",
  "direction": "inbound",
  "subject": "Account inquiry",
  "description": "Customer asked about account balance",
  "outcome": "Resolved",
  "duration_minutes": 5,
  "channel": "phone",
  "agent_name": "John Agent"
}
```

### POST /crm/opportunities
Create sales opportunity.

**Request Body:**
```json
{
  "customer_id": 1,
  "title": "Premium Account Upgrade",
  "description": "Customer interested in premium features",
  "estimated_value": 1000000,
  "probability": 0.7,
  "stage": "qualification",
  "expected_close_date": "2026-02-15T00:00:00Z"
}
```

### GET /crm/opportunities
List opportunities.

### GET /crm/analytics/dashboard
Get CRM dashboard analytics.

**Response:**
```json
{
  "customers": {
    "total": 150,
    "active": 140,
    "new_this_month": 25
  },
  "opportunities": {
    "total": 45,
    "open": 30,
    "pipeline_value": 50000000
  },
  "interactions": {
    "total": 500,
    "this_week": 75
  }
}
```
