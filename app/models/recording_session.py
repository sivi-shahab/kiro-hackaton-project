from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class RecordingSession(Base):
    __tablename__ = "recording_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), unique=True, nullable=False)
    
    # Recording state
    is_recording = Column(Boolean, default=False)
    duration = Column(Float, default=0.0)  # seconds
    process_step = Column(Integer, default=0)  # 0-4 processing steps
    
    # Recording metadata
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    file_size = Column(Integer)  # bytes
    audio_format = Column(String(10), default="webm")
    
    # Processing status
    status = Column(String(50), default="IDLE")  # IDLE, RECORDING, PROCESSING, COMPLETED, ERROR
    processing_stage = Column(String(50))  # current processing stage
    
    # Results
    transcription_result = Column(JSON)
    processing_results = Column(JSON)
    error_message = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<RecordingSession(id={self.id}, status='{self.status}', duration={self.duration})>"
