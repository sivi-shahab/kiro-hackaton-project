from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_
from pydantic import BaseModel
from typing import List, Optional, Dict
import base64
import uuid
import json
from datetime import datetime
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import get_db
from shared.auth import get_current_user
from shared.audio_audit import AudioAudit, AudioProcessingStep, ComplianceResult, PIIDetection
from shared.audio_pipeline import AudioProcessor, TranscriptionEngine, ComplianceChecker, PIIRedactor, AudioSynthesizer
from shared.middleware import add_middleware

# Schemas
class AudioUploadRequest(BaseModel):
    filename: str
    audio_base64: str
    metadata: Optional[Dict] = None

class AudioUploadResponse(BaseModel):
    audit_id: str
    status: str
    message: str
    estimated_processing_time: int

class ProcessingStepResponse(BaseModel):
    step_name: str
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    metadata: Optional[Dict]

class AuditStatusResponse(BaseModel):
    audit_id: str
    status: str
    progress_percentage: int
    current_step: str
    processing_steps: List[ProcessingStepResponse]
    created_at: datetime
    completed_at: Optional[datetime]

class AuditResultResponse(BaseModel):
    audit_id: str
    filename: str
    duration_seconds: float
    transcription: Dict
    compliance_result: Dict
    pii_analysis: Dict
    synthesis: Dict
    recommendations: List[str]

# App
app = FastAPI(title="Hypatix.AI Audio Audit Module", version="1.0.0")
add_middleware(app, "audio-audit-service")

# Initialize processors
audio_processor = AudioProcessor()
transcription_engine = TranscriptionEngine()
compliance_checker = ComplianceChecker()
pii_redactor = PIIRedactor()
audio_synthesizer = AudioSynthesizer()

@app.post("/upload", response_model=AudioUploadResponse)
async def upload_audio(
    request: AudioUploadRequest,
    background_tasks: BackgroundTasks,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload audio file for audit processing"""
    
    try:
        # Decode base64 audio
        audio_data = base64.b64decode(request.audio_base64)
        file_size = len(audio_data)
        
        # Validate file size (max 50MB)
        if file_size > 50 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File too large (max 50MB)")
        
        # Generate audit ID
        audit_id = str(uuid.uuid4())
        
        # Create audit record
        audio_audit = AudioAudit(
            audit_id=audit_id,
            filename=request.filename,
            file_size=file_size,
            upload_user_id=user.get("id"),
            status="uploaded"
        )
        
        db.add(audio_audit)
        await db.commit()
        
        # Initialize processing steps
        steps = ["preprocessing", "transcription", "compliance", "redaction", "synthesis"]
        for step in steps:
            processing_step = AudioProcessingStep(
                audit_id=audit_id,
                step_name=step,
                status="pending"
            )
            db.add(processing_step)
        
        await db.commit()
        
        # Start background processing
        background_tasks.add_task(
            process_audio_pipeline,
            audit_id,
            audio_data,
            request.metadata or {}
        )
        
        return AudioUploadResponse(
            audit_id=audit_id,
            status="processing",
            message="Audio uploaded successfully. Processing started.",
            estimated_processing_time=120  # seconds
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/status/{audit_id}", response_model=AuditStatusResponse)
async def get_audit_status(
    audit_id: str,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get audit processing status"""
    
    # Get audit record
    audit_query = select(AudioAudit).where(AudioAudit.audit_id == audit_id)
    audit_result = await db.execute(audit_query)
    audit = audit_result.scalar_one_or_none()
    
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    # Get processing steps
    steps_query = select(AudioProcessingStep).where(
        AudioProcessingStep.audit_id == audit_id
    ).order_by(AudioProcessingStep.id)
    steps_result = await db.execute(steps_query)
    steps = steps_result.scalars().all()
    
    # Calculate progress
    completed_steps = sum(1 for step in steps if step.status == "completed")
    total_steps = len(steps)
    progress_percentage = int((completed_steps / total_steps) * 100) if total_steps > 0 else 0
    
    # Current step
    current_step = "completed"
    for step in steps:
        if step.status in ["pending", "processing"]:
            current_step = step.step_name
            break
    
    processing_steps = [
        ProcessingStepResponse(
            step_name=step.step_name,
            status=step.status,
            started_at=step.started_at,
            completed_at=step.completed_at,
            metadata=step.metadata
        )
        for step in steps
    ]
    
    return AuditStatusResponse(
        audit_id=audit_id,
        status=audit.status,
        progress_percentage=progress_percentage,
        current_step=current_step,
        processing_steps=processing_steps,
        created_at=audit.created_at,
        completed_at=audit.completed_at
    )

@app.get("/result/{audit_id}", response_model=AuditResultResponse)
async def get_audit_result(
    audit_id: str,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get completed audit results"""
    
    # Get audit record
    audit_query = select(AudioAudit).where(AudioAudit.audit_id == audit_id)
    audit_result = await db.execute(audit_query)
    audit = audit_result.scalar_one_or_none()
    
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    if audit.status != "completed":
        raise HTTPException(status_code=400, detail="Audit processing not completed")
    
    # Get processing results
    steps_query = select(AudioProcessingStep).where(
        AudioProcessingStep.audit_id == audit_id
    )
    steps_result = await db.execute(steps_query)
    steps = steps_result.scalars().all()
    
    # Compile results
    results = {}
    for step in steps:
        if step.output_data:
            results[step.step_name] = json.loads(step.output_data)
    
    # Get compliance results
    compliance_query = select(ComplianceResult).where(
        ComplianceResult.audit_id == audit_id
    ).order_by(desc(ComplianceResult.created_at)).limit(1)
    compliance_result = await db.execute(compliance_query)
    compliance = compliance_result.scalar_one_or_none()
    
    # Get PII detections
    pii_query = select(PIIDetection).where(PIIDetection.audit_id == audit_id)
    pii_result = await db.execute(pii_query)
    pii_detections = pii_result.scalars().all()
    
    pii_analysis = {
        "detections": [
            {
                "pii_type": pii.pii_type,
                "original_text": pii.original_text,
                "redacted_text": pii.redacted_text,
                "confidence_score": pii.confidence_score
            }
            for pii in pii_detections
        ],
        "total_pii_found": len(pii_detections)
    }
    
    return AuditResultResponse(
        audit_id=audit_id,
        filename=audit.filename,
        duration_seconds=audit.duration_seconds or 0,
        transcription=results.get("transcription", {}),
        compliance_result={
            "risk_score": compliance.risk_score if compliance else 0,
            "risk_level": compliance.risk_level if compliance else "unknown",
            "violations": compliance.violations if compliance else [],
            "recommendations": compliance.recommendations if compliance else []
        },
        pii_analysis=pii_analysis,
        synthesis=results.get("synthesis", {}),
        recommendations=results.get("synthesis", {}).get("recommendations", [])
    )

@app.get("/audits", response_model=List[Dict])
async def list_audits(
    limit: int = 50,
    offset: int = 0,
    status: Optional[str] = None,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List audio audits"""
    
    query = select(AudioAudit).order_by(desc(AudioAudit.created_at))
    
    if status:
        query = query.where(AudioAudit.status == status)
    
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    audits = result.scalars().all()
    
    return [
        {
            "audit_id": audit.audit_id,
            "filename": audit.filename,
            "status": audit.status,
            "duration_seconds": audit.duration_seconds,
            "created_at": audit.created_at.isoformat(),
            "completed_at": audit.completed_at.isoformat() if audit.completed_at else None
        }
        for audit in audits
    ]

@app.get("/compliance-dashboard")
async def get_compliance_dashboard(
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get compliance dashboard metrics"""
    
    # Get compliance statistics
    total_audits = await db.scalar(select(AudioAudit).count())
    completed_audits = await db.scalar(
        select(AudioAudit).where(AudioAudit.status == "completed").count()
    )
    
    # Risk level distribution
    high_risk = await db.scalar(
        select(ComplianceResult).where(
            ComplianceResult.risk_level.in_(["high", "critical"])
        ).count()
    )
    
    return {
        "total_audits": total_audits,
        "completed_audits": completed_audits,
        "processing_rate": (completed_audits / total_audits * 100) if total_audits > 0 else 0,
        "high_risk_audits": high_risk,
        "compliance_metrics": {
            "bi_violations": await _count_violations("bi", db),
            "ojk_violations": await _count_violations("ojk", db),
            "pii_exposures": await db.scalar(select(PIIDetection).count())
        }
    }

# Background processing function
async def process_audio_pipeline(audit_id: str, audio_data: bytes, metadata: Dict):
    """Process audio through the complete pipeline"""
    
    async with AsyncSessionLocal() as db:
        try:
            # Update audit status
            await _update_audit_status(audit_id, "processing", db)
            
            # Step 1: Preprocessing
            await _update_step_status(audit_id, "preprocessing", "processing", db)
            preprocessing_result = audio_processor.preprocess_audio(audio_data)
            await _save_step_result(audit_id, "preprocessing", preprocessing_result, db)
            
            # Update duration
            await db.execute(
                AudioAudit.__table__.update()
                .where(AudioAudit.audit_id == audit_id)
                .values(duration_seconds=preprocessing_result["duration"])
            )
            
            # Step 2: Transcription
            await _update_step_status(audit_id, "transcription", "processing", db)
            transcription_result = transcription_engine.transcribe_audio(audio_data)
            await _save_step_result(audit_id, "transcription", transcription_result, db)
            
            # Step 3: Compliance Check
            await _update_step_status(audit_id, "compliance", "processing", db)
            compliance_result = compliance_checker.check_compliance(
                transcription_result["transcript"]
            )
            await _save_step_result(audit_id, "compliance", compliance_result, db)
            
            # Save compliance result
            compliance_record = ComplianceResult(
                audit_id=audit_id,
                compliance_type="bi_ojk",
                risk_score=compliance_result["risk_score"],
                risk_level=compliance_result["risk_level"],
                violations=compliance_result["violations"],
                recommendations=compliance_result["recommendations"]
            )
            db.add(compliance_record)
            
            # Step 4: PII Redaction
            await _update_step_status(audit_id, "redaction", "processing", db)
            pii_result = pii_redactor.detect_and_redact_pii(
                transcription_result["transcript"]
            )
            await _save_step_result(audit_id, "redaction", pii_result, db)
            
            # Save PII detections
            for detection in pii_result["detections"]:
                pii_record = PIIDetection(
                    audit_id=audit_id,
                    pii_type=detection["pii_type"],
                    original_text=detection["original_text"],
                    redacted_text=detection["redacted_text"],
                    confidence_score=detection["confidence_score"],
                    position_start=detection["position_start"],
                    position_end=detection["position_end"]
                )
                db.add(pii_record)
            
            # Step 5: Synthesis
            await _update_step_status(audit_id, "synthesis", "processing", db)
            synthesis_data = {
                "duration": preprocessing_result["duration"],
                "transcription": transcription_result,
                "compliance": compliance_result,
                "pii": pii_result,
                "processing_time": 120  # Simulated
            }
            synthesis_result = audio_synthesizer.synthesize_results(synthesis_data)
            await _save_step_result(audit_id, "synthesis", synthesis_result, db)
            
            # Complete audit
            await _update_audit_status(audit_id, "completed", db)
            await db.execute(
                AudioAudit.__table__.update()
                .where(AudioAudit.audit_id == audit_id)
                .values(completed_at=datetime.now())
            )
            
            await db.commit()
            
        except Exception as e:
            # Mark as failed
            await _update_audit_status(audit_id, "failed", db)
            await db.commit()
            print(f"Audio processing failed for {audit_id}: {str(e)}")

# Helper functions
async def _update_audit_status(audit_id: str, status: str, db: AsyncSession):
    """Update audit status"""
    await db.execute(
        AudioAudit.__table__.update()
        .where(AudioAudit.audit_id == audit_id)
        .values(status=status)
    )

async def _update_step_status(audit_id: str, step_name: str, status: str, db: AsyncSession):
    """Update processing step status"""
    update_data = {"status": status}
    if status == "processing":
        update_data["started_at"] = datetime.now()
    elif status == "completed":
        update_data["completed_at"] = datetime.now()
    
    await db.execute(
        AudioProcessingStep.__table__.update()
        .where(and_(
            AudioProcessingStep.audit_id == audit_id,
            AudioProcessingStep.step_name == step_name
        ))
        .values(**update_data)
    )

async def _save_step_result(audit_id: str, step_name: str, result: Dict, db: AsyncSession):
    """Save step processing result"""
    await db.execute(
        AudioProcessingStep.__table__.update()
        .where(and_(
            AudioProcessingStep.audit_id == audit_id,
            AudioProcessingStep.step_name == step_name
        ))
        .values(
            status="completed",
            output_data=json.dumps(result),
            completed_at=datetime.now()
        )
    )

async def _count_violations(violation_type: str, db: AsyncSession) -> int:
    """Count compliance violations by type"""
    # Simplified count - in production, parse JSON violations
    return await db.scalar(
        select(ComplianceResult).where(
            ComplianceResult.compliance_type.contains(violation_type)
        ).count()
    )

# Import AsyncSessionLocal
from shared.database import AsyncSessionLocal

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "audio-audit"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8009)
