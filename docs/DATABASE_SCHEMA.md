# Database Schema Documentation

## 📊 Database Overview

TalkBot menggunakan PostgreSQL sebagai database utama dengan struktur yang mendukung Clean Architecture principles.

### Connection Details
- **Database**: PostgreSQL 15
- **Default URL**: `postgresql://postgres:password@localhost:5433/talkbot_db`
- **ORM**: SQLAlchemy 2.0

---

## 🗄️ Core Tables

### users
Tabel untuk manajemen user dan authentication.

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    role VARCHAR(20) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**Indexes:**
- `users_username_idx` on `username`
- `users_email_idx` on `email`

**Roles:**
- `admin`: Full system access
- `user`: Standard user access
- `viewer`: Read-only access

### customers
Tabel untuk data customer utama.

```sql
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    customer_code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    address TEXT,
    date_of_birth TIMESTAMP,
    gender VARCHAR(10),
    occupation VARCHAR(100),
    income_range VARCHAR(50),
    status VARCHAR(20) DEFAULT 'active',
    customer_type VARCHAR(30) DEFAULT 'individual',
    risk_level VARCHAR(20) DEFAULT 'low',
    tags JSON,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**Indexes:**
- `customers_code_idx` on `customer_code`
- `customers_phone_idx` on `phone`
- `customers_email_idx` on `email`

**Status Values:**
- `active`: Customer aktif
- `inactive`: Customer tidak aktif
- `blocked`: Customer diblokir

**Customer Types:**
- `individual`: Perorangan
- `corporate`: Perusahaan

**Risk Levels:**
- `low`: Risiko rendah
- `medium`: Risiko sedang
- `high`: Risiko tinggi

---

## 📞 Voice Call Tables

### call_schedules
Tabel untuk penjadwalan panggilan otomatis.

```sql
CREATE TABLE call_schedules (
    id SERIAL PRIMARY KEY,
    phone_number VARCHAR(20) NOT NULL,
    customer_name VARCHAR(100),
    scheduled_time TIMESTAMP NOT NULL,
    call_type VARCHAR(50) DEFAULT 'reminder',
    script_template TEXT,
    status VARCHAR(20) DEFAULT 'scheduled',
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    created_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);
```

**Indexes:**
- `call_schedules_scheduled_time_idx` on `scheduled_time`
- `call_schedules_status_idx` on `status`

**Call Types:**
- `reminder`: Panggilan pengingat
- `survey`: Panggilan survei
- `follow_up`: Panggilan tindak lanjut
- `marketing`: Panggilan marketing

**Status Values:**
- `scheduled`: Terjadwal
- `calling`: Sedang menelepon
- `completed`: Selesai
- `failed`: Gagal

---

## 🎵 Audio Processing Tables

### audio_processing
Tabel untuk tracking pemrosesan audio.

```sql
CREATE TABLE audio_processing (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    original_size INTEGER,
    status VARCHAR(50) DEFAULT 'uploaded',
    pipeline_stage VARCHAR(50) DEFAULT 'preprocessing',
    transcription_text TEXT,
    compliance_score FLOAT,
    compliance_issues JSON,
    pii_detected JSON,
    redacted_text TEXT,
    synthesis_audio_path VARCHAR(500),
    processing_time FLOAT,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);
```

**Pipeline Stages:**
1. `preprocessing`: Validasi dan konversi audio
2. `transcription`: Speech-to-text dengan Gemini
3. `compliance`: Pengecekan BI/OJK compliance
4. `pii_detection`: Deteksi informasi pribadi
5. `pii_redaction`: Redaksi data sensitif
6. `enhancement`: Perbaikan teks dengan Gemini
7. `synthesis`: Text-to-speech generation

---

## 📚 Dictionary & Knowledge Tables

### dictionaries
Tabel untuk kamus domain-specific.

```sql
CREATE TABLE dictionaries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    category VARCHAR(50) DEFAULT 'general',
    language VARCHAR(10) DEFAULT 'id-ID',
    is_active BOOLEAN DEFAULT TRUE,
    priority INTEGER DEFAULT 1,
    word_count INTEGER DEFAULT 0,
    usage_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### dictionary_entries
Tabel untuk entri kata dalam kamus.

```sql
CREATE TABLE dictionary_entries (
    id SERIAL PRIMARY KEY,
    dictionary_id INTEGER REFERENCES dictionaries(id),
    word VARCHAR(200) NOT NULL,
    pronunciation VARCHAR(500),
    definition TEXT,
    context_tags JSON,
    usage_examples JSON,
    synonyms JSON,
    common_mishears JSON,
    correction_weight FLOAT DEFAULT 1.0,
    word_type VARCHAR(50),
    frequency_score FLOAT DEFAULT 0.0,
    confidence_boost FLOAT DEFAULT 0.1,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**Word Types:**
- `noun`: Kata benda
- `verb`: Kata kerja
- `adjective`: Kata sifat
- `phrase`: Frasa
- `acronym`: Akronim

### documents
Tabel untuk dokumen RAG knowledge base.

```sql
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    file_size INTEGER,
    status VARCHAR(50) DEFAULT 'uploaded',
    processing_stage VARCHAR(50) DEFAULT 'extraction',
    extracted_text TEXT,
    doc_metadata JSON,
    chunk_count INTEGER DEFAULT 0,
    embedding_model VARCHAR(100),
    processing_time FLOAT,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    processed_at TIMESTAMP
);
```

### document_chunks
Tabel untuk chunks dokumen dengan embeddings.

```sql
CREATE TABLE document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id),
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    content_hash VARCHAR(64),
    page_number INTEGER,
    section_title VARCHAR(500),
    chunk_type VARCHAR(50) DEFAULT 'text',
    embedding_vector JSON,
    embedding_model VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 👔 CRM Tables

### customer_interactions
Tabel untuk tracking interaksi customer.

```sql
CREATE TABLE customer_interactions (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    interaction_type VARCHAR(50) NOT NULL,
    direction VARCHAR(20) DEFAULT 'inbound',
    subject VARCHAR(200),
    description TEXT,
    outcome VARCHAR(100),
    duration_minutes INTEGER,
    status VARCHAR(30) DEFAULT 'completed',
    follow_up_required BOOLEAN DEFAULT FALSE,
    follow_up_date TIMESTAMP,
    channel VARCHAR(50),
    agent_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);
```

**Interaction Types:**
- `call`: Panggilan telepon
- `email`: Email
- `chat`: Chat online
- `meeting`: Pertemuan langsung

**Channels:**
- `phone`: Telepon
- `email`: Email
- `whatsapp`: WhatsApp
- `web`: Website
- `mobile_app`: Aplikasi mobile

### opportunities
Tabel untuk sales opportunities.

```sql
CREATE TABLE opportunities (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    opportunity_code VARCHAR(50) UNIQUE,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    product_type VARCHAR(100),
    estimated_value FLOAT,
    probability FLOAT DEFAULT 0.5,
    stage VARCHAR(50) DEFAULT 'prospecting',
    status VARCHAR(20) DEFAULT 'open',
    expected_close_date TIMESTAMP,
    actual_close_date TIMESTAMP,
    assigned_to VARCHAR(100),
    source VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**Opportunity Stages:**
- `prospecting`: Prospek awal
- `qualification`: Kualifikasi
- `proposal`: Proposal
- `negotiation`: Negosiasi
- `closed_won`: Menang
- `closed_lost`: Kalah

---

## 📋 Audit & Logging Tables

### audit_logs
Tabel untuk audit trail sistem.

```sql
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    action VARCHAR(255) NOT NULL,
    details TEXT,
    meta_data JSON,
    timestamp TIMESTAMP DEFAULT NOW()
);
```

**Common Actions:**
- `User Login`
- `Customer Created`
- `Voice Call Executed`
- `Audio Processing Completed`
- `Gemini API Called`

---

## 🔗 Relationships

### Primary Relationships
```
users (1) ──── (N) audit_logs (via meta_data)
customers (1) ──── (N) customer_interactions
customers (1) ──── (N) opportunities
dictionaries (1) ──── (N) dictionary_entries
documents (1) ──── (N) document_chunks
```

### Foreign Key Constraints
- `customer_interactions.customer_id` → `customers.id`
- `opportunities.customer_id` → `customers.id`
- `dictionary_entries.dictionary_id` → `dictionaries.id`
- `document_chunks.document_id` → `documents.id`

---

## 📊 Indexes & Performance

### Critical Indexes
```sql
-- Performance indexes
CREATE INDEX idx_customers_phone ON customers(phone);
CREATE INDEX idx_customers_email ON customers(email);
CREATE INDEX idx_call_schedules_scheduled_time ON call_schedules(scheduled_time);
CREATE INDEX idx_call_schedules_status ON call_schedules(status);
CREATE INDEX idx_audio_processing_status ON audio_processing(status);
CREATE INDEX idx_dictionary_entries_word ON dictionary_entries(word);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);

-- Composite indexes
CREATE INDEX idx_customers_status_type ON customers(status, customer_type);
CREATE INDEX idx_opportunities_stage_status ON opportunities(stage, status);
```

### Query Optimization Tips
1. **Use indexes** untuk filtering dan sorting
2. **Limit results** dengan pagination
3. **Select specific columns** daripada SELECT *
4. **Use prepared statements** untuk security
5. **Monitor slow queries** dengan pg_stat_statements

---

## 🔄 Migration Strategy

### Database Versioning
- Gunakan Alembic untuk database migrations
- Version control untuk schema changes
- Backup sebelum migration

### Sample Migration
```python
# migrations/001_initial_schema.py
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(50), nullable=False),
        sa.Column('email', sa.String(100), nullable=False),
        # ... other columns
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username'),
        sa.UniqueConstraint('email')
    )

def downgrade():
    op.drop_table('users')
```
