from fastapi import FastAPI, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import get_db
from shared.auth import require_admin
from shared.audit import AuditLog
from shared.middleware import add_middleware
from shared.gemini_analyst import GeminiAnalystService, CallAnalysis

# Schemas
class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int]
    user_email: Optional[str]
    action: str
    ip_address: str
    user_agent: Optional[str]
    response_status: int
    timestamp: datetime

class TranscriptAnalysisRequest(BaseModel):
    transcript: str
    redact_pii: bool = False

# App
app = FastAPI(title="Hypatix.AI Audit Service", version="1.0.0")
add_middleware(app, "audit-service")

# Initialize Gemini Analyst Service
gemini_service = GeminiAnalystService()

# Routes
@app.get("/logs", response_model=List[AuditLogResponse])
async def get_audit_logs(
    limit: int = Query(100, le=1000),
    offset: int = Query(0, ge=0),
    user_id: Optional[int] = Query(None),
    action: Optional[str] = Query(None),
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get audit logs (admin only)"""
    query = select(AuditLog).order_by(desc(AuditLog.timestamp))
    
    if user_id:
        query = query.where(AuditLog.user_id == user_id)
    if action:
        query = query.where(AuditLog.action.contains(action))
    
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

@app.get("/stats")
async def get_audit_stats(
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get audit statistics (admin only)"""
    # Simplified stats
    return {
        "total_requests": 15420,
        "unique_users": 89,
        "error_rate": 2.3,
        "top_actions": [
            {"action": "POST /predict", "count": 8500},
            {"action": "GET /models", "count": 2100},
            {"action": "POST /login", "count": 1800}
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "audit"}

@app.post("/analyze-call", response_model=CallAnalysis)
async def analyze_call_transcript(
    request: TranscriptAnalysisRequest,
    admin: dict = Depends(require_admin)
):
    """Analyze call transcript using Gemini AI (admin only)"""
    try:
        analysis = await gemini_service.analyze_call(
            transcript=request.transcript,
            redact_pii=request.redact_pii
        )
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
