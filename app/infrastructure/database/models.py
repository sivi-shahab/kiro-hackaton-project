from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class UserModel(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    role = Column(String(20), default="user")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)

class CustomerModel(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_code = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100))
    phone = Column(String(20))
    address = Column(Text)
    date_of_birth = Column(DateTime)
    gender = Column(String(10))
    occupation = Column(String(100))
    income_range = Column(String(50))
    status = Column(String(20), default="active")
    customer_type = Column(String(30), default="individual")
    risk_level = Column(String(20), default="low")
    tags = Column(JSON)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)

class CallScheduleModel(Base):
    __tablename__ = "call_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), nullable=False)
    customer_name = Column(String(100))
    scheduled_time = Column(DateTime, nullable=False)
    call_type = Column(String(50), default="reminder")
    script_template = Column(Text)
    status = Column(String(20), default="scheduled")
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.now)
    completed_at = Column(DateTime)

class AudioProcessingModel(Base):
    __tablename__ = "audio_processing"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_size = Column(Integer)
    status = Column(String(50), default="uploaded")
    pipeline_stage = Column(String(50), default="preprocessing")
    transcription_text = Column(Text)
    compliance_score = Column(Float)
    compliance_issues = Column(JSON)
    pii_detected = Column(JSON)
    redacted_text = Column(Text)
    synthesis_audio_path = Column(String(500))
    processing_time = Column(Float)
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    completed_at = Column(DateTime)

class DictionaryModel(Base):
    __tablename__ = "dictionaries"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    category = Column(String(50), default="general")
    language = Column(String(10), default="id-ID")
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=1)
    word_count = Column(Integer, default=0)
    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)

class DictionaryEntryModel(Base):
    __tablename__ = "dictionary_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    dictionary_id = Column(Integer, ForeignKey("dictionaries.id"), nullable=False)
    word = Column(String(200), nullable=False)
    pronunciation = Column(String(500))
    definition = Column(Text)
    context_tags = Column(JSON)
    usage_examples = Column(JSON)
    synonyms = Column(JSON)
    common_mishears = Column(JSON)
    correction_weight = Column(Float, default=1.0)
    word_type = Column(String(50))
    frequency_score = Column(Float, default=0.0)
    confidence_boost = Column(Float, default=0.1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)

class DocumentModel(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size = Column(Integer)
    status = Column(String(50), default="uploaded")
    processing_stage = Column(String(50), default="extraction")
    extracted_text = Column(Text)
    doc_metadata = Column(JSON)
    chunk_count = Column(Integer, default=0)
    embedding_model = Column(String(100))
    processing_time = Column(Float)
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    processed_at = Column(DateTime)

class AuditLogModel(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(255), nullable=False)
    details = Column(Text)
    meta_data = Column(JSON)
    timestamp = Column(DateTime, default=datetime.now)
