from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import uuid
import json
import asyncio
from app.database import get_db
from app.models.recording_session import RecordingSession
from app.core.interfaces import IGeminiService
from app.infrastructure.external import GeminiService

router = APIRouter(prefix="/recording", tags=["Recording Management"])

# Pydantic Models
class RecordingSessionCreate(BaseModel):
    audio_format: str = "webm"
    expected_duration: Optional[float] = None

class RecordingSessionUpdate(BaseModel):
    is_recording: Optional[bool] = None
    duration: Optional[float] = None
    process_step: Optional[int] = None
    status: Optional[str] = None
    processing_stage: Optional[str] = None

class RecordingSessionResponse(BaseModel):
    id: int
    session_id: str
    is_recording: bool
    duration: float
    process_step: int
    status: str
    processing_stage: Optional[str]
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    transcription_result: Optional[Dict]
    processing_results: Optional[Dict]
    created_at: datetime

    class Config:
        from_attributes = True

class AudioUploadRequest(BaseModel):
    session_id: str
    audio_data: str  # Base64 encoded
    duration: float
    file_size: int

# WebSocket Connection Manager for Real-time Updates
class RecordingConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[session_id] = websocket
    
    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
    
    async def send_update(self, session_id: str, message: Dict[str, Any]):
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_text(json.dumps(message))
            except:
                self.disconnect(session_id)

manager = RecordingConnectionManager()

# Recording Session Endpoints
@router.post("/sessions", response_model=RecordingSessionResponse)
async def create_recording_session(
    session_data: RecordingSessionCreate,
    db: Session = Depends(get_db)
):
    """Create new recording session"""
    
    session_id = str(uuid.uuid4())
    
    recording_session = RecordingSession(
        session_id=session_id,
        audio_format=session_data.audio_format,
        status="IDLE"
    )
    
    db.add(recording_session)
    db.commit()
    db.refresh(recording_session)
    
    return recording_session

@router.get("/sessions/{session_id}", response_model=RecordingSessionResponse)
async def get_recording_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get recording session by ID"""
    
    session = db.query(RecordingSession).filter(
        RecordingSession.session_id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Recording session not found")
    
    return session

@router.put("/sessions/{session_id}", response_model=RecordingSessionResponse)
async def update_recording_session(
    session_id: str,
    update_data: RecordingSessionUpdate,
    db: Session = Depends(get_db)
):
    """Update recording session state"""
    
    session = db.query(RecordingSession).filter(
        RecordingSession.session_id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Recording session not found")
    
    # Update fields
    update_dict = update_data.dict(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(session, field, value)
    
    # Handle state transitions
    if update_data.is_recording is not None:
        if update_data.is_recording:
            session.start_time = datetime.now()
            session.status = "RECORDING"
        else:
            session.end_time = datetime.now()
            session.status = "PROCESSING"
            session.process_step = 0
    
    session.updated_at = datetime.now()
    db.commit()
    db.refresh(session)
    
    # Send real-time update
    await manager.send_update(session_id, {
        "type": "session_update",
        "session": {
            "id": session.id,
            "session_id": session.session_id,
            "is_recording": session.is_recording,
            "duration": session.duration,
            "process_step": session.process_step,
            "status": session.status,
            "processing_stage": session.processing_stage
        }
    })
    
    return session

@router.post("/sessions/{session_id}/start")
async def start_recording(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Start recording for session"""
    
    session = db.query(RecordingSession).filter(
        RecordingSession.session_id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Recording session not found")
    
    session.is_recording = True
    session.start_time = datetime.now()
    session.status = "RECORDING"
    session.duration = 0.0
    session.updated_at = datetime.now()
    
    db.commit()
    
    # Send real-time update
    await manager.send_update(session_id, {
        "type": "recording_started",
        "session_id": session_id,
        "start_time": session.start_time.isoformat()
    })
    
    return {"message": "Recording started", "session_id": session_id}

@router.post("/sessions/{session_id}/stop")
async def stop_recording(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Stop recording for session"""
    
    session = db.query(RecordingSession).filter(
        RecordingSession.session_id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Recording session not found")
    
    session.is_recording = False
    session.end_time = datetime.now()
    session.status = "PROCESSING"
    session.process_step = 0
    session.updated_at = datetime.now()
    
    # Calculate final duration
    if session.start_time:
        duration = (session.end_time - session.start_time).total_seconds()
        session.duration = duration
    
    db.commit()
    
    # Send real-time update
    await manager.send_update(session_id, {
        "type": "recording_stopped",
        "session_id": session_id,
        "duration": session.duration,
        "status": "PROCESSING"
    })
    
    return {"message": "Recording stopped", "session_id": session_id, "duration": session.duration}

@router.post("/sessions/{session_id}/upload")
async def upload_audio(
    session_id: str,
    upload_data: AudioUploadRequest,
    db: Session = Depends(get_db)
):
    """Upload recorded audio and start processing"""
    
    session = db.query(RecordingSession).filter(
        RecordingSession.session_id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Recording session not found")
    
    # Update session with upload info
    session.duration = upload_data.duration
    session.file_size = upload_data.file_size
    session.status = "PROCESSING"
    session.process_step = 1
    session.processing_stage = "audio_upload"
    session.updated_at = datetime.now()
    
    db.commit()
    
    # Send processing update
    await manager.send_update(session_id, {
        "type": "processing_update",
        "session_id": session_id,
        "process_step": 1,
        "processing_stage": "audio_upload",
        "message": "Audio uploaded successfully"
    })
    
    # Start background processing
    asyncio.create_task(process_audio_pipeline(session_id, upload_data.audio_data, db))
    
    return {"message": "Audio uploaded, processing started", "session_id": session_id}

async def process_audio_pipeline(session_id: str, audio_data: str, db: Session):
    """Background audio processing with step-by-step updates"""
    
    session = db.query(RecordingSession).filter(
        RecordingSession.session_id == session_id
    ).first()
    
    if not session:
        return
    
    gemini_service = GeminiService()
    
    try:
        # Step 1: Preprocessing
        session.process_step = 1
        session.processing_stage = "preprocessing"
        db.commit()
        
        await manager.send_update(session_id, {
            "type": "processing_update",
            "process_step": 1,
            "processing_stage": "preprocessing",
            "message": "Preprocessing audio..."
        })
        
        await asyncio.sleep(2)  # Simulate preprocessing
        
        # Step 2: Transcription
        session.process_step = 2
        session.processing_stage = "transcription"
        db.commit()
        
        await manager.send_update(session_id, {
            "type": "processing_update",
            "process_step": 2,
            "processing_stage": "transcription",
            "message": "Converting speech to text..."
        })
        
        # Simulate Gemini transcription
        transcription_result = await gemini_service.transcribe_audio("", "")
        
        # Step 3: Enhancement
        session.process_step = 3
        session.processing_stage = "enhancement"
        db.commit()
        
        await manager.send_update(session_id, {
            "type": "processing_update",
            "process_step": 3,
            "processing_stage": "enhancement",
            "message": "Enhancing transcription..."
        })
        
        enhancement_result = await gemini_service.enhance_transcription(
            transcription_result.get("transcription", ""), ""
        )
        
        # Step 4: Compliance Check
        session.process_step = 4
        session.processing_stage = "compliance"
        db.commit()
        
        await manager.send_update(session_id, {
            "type": "processing_update",
            "process_step": 4,
            "processing_stage": "compliance",
            "message": "Checking compliance..."
        })
        
        compliance_result = await gemini_service.check_compliance(
            enhancement_result.get("enhanced_text", ""), ""
        )
        
        # Complete processing
        session.status = "COMPLETED"
        session.process_step = 4
        session.processing_stage = "completed"
        session.transcription_result = transcription_result
        session.processing_results = {
            "transcription": transcription_result,
            "enhancement": enhancement_result,
            "compliance": compliance_result
        }
        session.updated_at = datetime.now()
        db.commit()
        
        # Send completion update
        await manager.send_update(session_id, {
            "type": "processing_completed",
            "session_id": session_id,
            "results": {
                "transcription": transcription_result.get("transcription", ""),
                "enhanced_text": enhancement_result.get("enhanced_text", ""),
                "compliance_score": compliance_result.get("compliance_score", 0)
            }
        })
        
    except Exception as e:
        # Handle processing error
        session.status = "ERROR"
        session.error_message = str(e)
        session.updated_at = datetime.now()
        db.commit()
        
        await manager.send_update(session_id, {
            "type": "processing_error",
            "session_id": session_id,
            "error": str(e)
        })

# WebSocket endpoint for real-time updates
@router.websocket("/sessions/{session_id}/ws")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(session_id, websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(session_id)

@router.get("/sessions")
async def list_recording_sessions(
    status: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List recording sessions"""
    
    query = db.query(RecordingSession)
    
    if status:
        query = query.filter(RecordingSession.status == status)
    
    sessions = query.order_by(RecordingSession.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": session.id,
            "session_id": session.session_id,
            "status": session.status,
            "duration": session.duration,
            "process_step": session.process_step,
            "created_at": session.created_at,
            "updated_at": session.updated_at
        }
        for session in sessions
    ]
