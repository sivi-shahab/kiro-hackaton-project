from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
from app.database import get_db
from app.models.audit_log import AuditLog
from app.models.core import User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/audit", tags=["Audit Module"])

class AuditLogResponse(BaseModel):
    id: int
    action: str
    details: Optional[str]
    meta_data: Optional[dict]
    timestamp: datetime

    class Config:
        from_attributes = True

class AuditLogCreate(BaseModel):
    action: str
    details: Optional[str] = None
    meta_data: Optional[dict] = None

class AuditStats(BaseModel):
    total_logs: int
    today_logs: int
    top_actions: List[dict]
    activity_by_hour: List[dict]

@router.get("/logs", response_model=List[AuditLogResponse])
async def get_audit_logs(
    action: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(100, le=1000),
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get audit logs with filtering"""
    
    if current_user.role not in ["admin", "viewer"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    query = db.query(AuditLog)
    
    # Apply filters
    if action:
        query = query.filter(AuditLog.action.ilike(f"%{action}%"))
    
    if start_date:
        query = query.filter(AuditLog.timestamp >= start_date)
    
    if end_date:
        query = query.filter(AuditLog.timestamp <= end_date)
    
    # Order by most recent first
    query = query.order_by(desc(AuditLog.timestamp))
    
    return query.offset(offset).limit(limit).all()

@router.get("/logs/{log_id}", response_model=AuditLogResponse)
async def get_audit_log(
    log_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific audit log"""
    
    if current_user.role not in ["admin", "viewer"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    log = db.query(AuditLog).filter(AuditLog.id == log_id).first()
    if not log:
        raise HTTPException(status_code=404, detail="Audit log not found")
    
    return log

@router.post("/logs", response_model=AuditLogResponse)
async def create_audit_log(
    log_data: AuditLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new audit log entry"""
    
    audit_log = AuditLog(
        action=log_data.action,
        details=log_data.details,
        meta_data=log_data.meta_data or {}
    )
    
    db.add(audit_log)
    db.commit()
    db.refresh(audit_log)
    
    return audit_log

@router.get("/stats", response_model=AuditStats)
async def get_audit_stats(
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get audit statistics"""
    
    if current_user.role not in ["admin", "viewer"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    start_date = datetime.now() - timedelta(days=days)
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Total logs in period
    total_logs = db.query(AuditLog).filter(AuditLog.timestamp >= start_date).count()
    
    # Today's logs
    today_logs = db.query(AuditLog).filter(AuditLog.timestamp >= today_start).count()
    
    # Top actions
    top_actions_query = db.query(
        AuditLog.action,
        func.count(AuditLog.id).label('count')
    ).filter(
        AuditLog.timestamp >= start_date
    ).group_by(AuditLog.action).order_by(desc('count')).limit(10)
    
    top_actions = [
        {"action": row.action, "count": row.count}
        for row in top_actions_query.all()
    ]
    
    # Activity by hour (last 24 hours)
    last_24h = datetime.now() - timedelta(hours=24)
    activity_query = db.query(
        func.extract('hour', AuditLog.timestamp).label('hour'),
        func.count(AuditLog.id).label('count')
    ).filter(
        AuditLog.timestamp >= last_24h
    ).group_by('hour').order_by('hour')
    
    activity_by_hour = [
        {"hour": int(row.hour), "count": row.count}
        for row in activity_query.all()
    ]
    
    return AuditStats(
        total_logs=total_logs,
        today_logs=today_logs,
        top_actions=top_actions,
        activity_by_hour=activity_by_hour
    )

@router.get("/actions")
async def get_audit_actions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of all audit actions"""
    
    if current_user.role not in ["admin", "viewer"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    actions = db.query(AuditLog.action).distinct().all()
    return {"actions": [action[0] for action in actions]}

@router.delete("/logs/cleanup")
async def cleanup_old_logs(
    days: int = Query(90, description="Delete logs older than X days"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Clean up old audit logs"""
    
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    cutoff_date = datetime.now() - timedelta(days=days)
    
    deleted_count = db.query(AuditLog).filter(
        AuditLog.timestamp < cutoff_date
    ).delete()
    
    db.commit()
    
    return {
        "message": f"Cleaned up {deleted_count} audit logs older than {days} days",
        "deleted_count": deleted_count,
        "cutoff_date": cutoff_date.isoformat()
    }

@router.get("/export")
async def export_audit_logs(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    action: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export audit logs to JSON"""
    
    if current_user.role not in ["admin", "viewer"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    query = db.query(AuditLog)
    
    if start_date:
        query = query.filter(AuditLog.timestamp >= start_date)
    if end_date:
        query = query.filter(AuditLog.timestamp <= end_date)
    if action:
        query = query.filter(AuditLog.action.ilike(f"%{action}%"))
    
    logs = query.order_by(desc(AuditLog.timestamp)).all()
    
    export_data = {
        "export_date": datetime.now().isoformat(),
        "total_records": len(logs),
        "filters": {
            "start_date": start_date.isoformat() if start_date else None,
            "end_date": end_date.isoformat() if end_date else None,
            "action": action
        },
        "logs": [
            {
                "id": log.id,
                "action": log.action,
                "details": log.details,
                "meta_data": log.meta_data,
                "timestamp": log.timestamp.isoformat()
            }
            for log in logs
        ]
    }
    
    return export_data
