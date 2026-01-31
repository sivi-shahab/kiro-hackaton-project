from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class AudioProcessing(Base):
    __tablename__ = "audio_processing"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_size = Column(Integer)  # bytes
    status = Column(String(50), default="uploaded")  # uploaded, processing, completed, failed
    pipeline_stage = Column(String(50), default="preprocessing")  # preprocessing, transcription, compliance, pii_redaction, synthesis
    
    # Processing results
    transcription_text = Column(Text)
    compliance_score = Column(Float)
    compliance_issues = Column(JSON)
    pii_detected = Column(JSON)
    redacted_text = Column(Text)
    synthesis_audio_path = Column(String(500))
    
    # Metadata
    processing_time = Column(Float)  # seconds
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    completed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<AudioProcessing(filename='{self.filename}', status='{self.status}')>"
