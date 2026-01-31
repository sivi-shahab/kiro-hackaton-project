from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean, JSON
from sqlalchemy.sql import func
from shared.database import Base

class AudioAudit(Base):
    __tablename__ = "audio_audits"
    
    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String, unique=True, index=True)
    filename = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    duration_seconds = Column(Float, nullable=True)
    upload_user_id = Column(Integer, nullable=True)
    status = Column(String, default="uploaded")  # uploaded, processing, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

class AudioProcessingStep(Base):
    __tablename__ = "audio_processing_steps"
    
    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String, nullable=False)
    step_name = Column(String, nullable=False)  # preprocessing, transcription, compliance, redaction, synthesis
    status = Column(String, default="pending")  # pending, processing, completed, failed
    input_data = Column(Text, nullable=True)
    output_data = Column(Text, nullable=True)
    metadata = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

class ComplianceResult(Base):
    __tablename__ = "compliance_results"
    
    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String, nullable=False)
    compliance_type = Column(String, nullable=False)  # bi, ojk, gdpr
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)  # low, medium, high, critical
    violations = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class PIIDetection(Base):
    __tablename__ = "pii_detections"
    
    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String, nullable=False)
    pii_type = Column(String, nullable=False)  # name, phone, email, id_number, account
    original_text = Column(Text, nullable=False)
    redacted_text = Column(Text, nullable=False)
    confidence_score = Column(Float, nullable=False)
    position_start = Column(Integer, nullable=False)
    position_end = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
