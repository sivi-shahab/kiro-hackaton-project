from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
from app.database import get_db
from app.models.call_schedule import CallSchedule
from app.services.voice_call_service import VoiceCallService

router = APIRouter(prefix="/voice-call", tags=["Voice Call Agent"])

class CallScheduleCreate(BaseModel):
    phone_number: str
    customer_name: Optional[str] = None
    scheduled_time: datetime
    call_type: str = "reminder"
    script_template: Optional[str] = None
    max_retries: int = 3

class CallScheduleResponse(BaseModel):
    id: int
    phone_number: str
    customer_name: Optional[str]
    scheduled_time: datetime
    call_type: str
    status: str
    retry_count: int
    created_at: datetime

    class Config:
        from_attributes = True

@router.post("/schedule", response_model=CallScheduleResponse)
async def schedule_call(call_data: CallScheduleCreate, db: Session = Depends(get_db)):
    """Schedule a new automated call"""
    
    # Validate scheduled time is in future
    if call_data.scheduled_time <= datetime.now():
        raise HTTPException(status_code=400, detail="Scheduled time must be in the future")
    
    # Default script template
    default_script = f"""
    Hello {call_data.customer_name or 'valued customer'}, 
    this is an automated call from our system. 
    We're calling to remind you about your upcoming appointment.
    Thank you for your time.
    """
    
    call_schedule = CallSchedule(
        phone_number=call_data.phone_number,
        customer_name=call_data.customer_name,
        scheduled_time=call_data.scheduled_time,
        call_type=call_data.call_type,
        script_template=call_data.script_template or default_script,
        max_retries=call_data.max_retries
    )
    
    db.add(call_schedule)
    db.commit()
    db.refresh(call_schedule)
    
    return call_schedule

@router.get("/schedules", response_model=List[CallScheduleResponse])
async def get_call_schedules(
    status: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get list of scheduled calls"""
    query = db.query(CallSchedule)
    
    if status:
        query = query.filter(CallSchedule.status == status)
    
    return query.limit(limit).all()

@router.get("/schedules/{call_id}", response_model=CallScheduleResponse)
async def get_call_schedule(call_id: int, db: Session = Depends(get_db)):
    """Get specific call schedule"""
    call_schedule = db.query(CallSchedule).filter(CallSchedule.id == call_id).first()
    
    if not call_schedule:
        raise HTTPException(status_code=404, detail="Call schedule not found")
    
    return call_schedule

@router.post("/schedules/{call_id}/execute")
async def execute_call_now(call_id: int, db: Session = Depends(get_db)):
    """Execute a scheduled call immediately"""
    call_schedule = db.query(CallSchedule).filter(CallSchedule.id == call_id).first()
    
    if not call_schedule:
        raise HTTPException(status_code=404, detail="Call schedule not found")
    
    if call_schedule.status == "completed":
        raise HTTPException(status_code=400, detail="Call already completed")
    
    # Execute call using voice service
    voice_service = VoiceCallService()
    result = await voice_service.make_call(call_schedule)
    
    # Update status based on result
    if result["success"]:
        call_schedule.status = "completed"
        call_schedule.completed_at = datetime.now()
    else:
        call_schedule.retry_count += 1
        if call_schedule.retry_count >= call_schedule.max_retries:
            call_schedule.status = "failed"
        else:
            call_schedule.status = "scheduled"
    
    db.commit()
    
    return {"message": "Call executed", "result": result}

@router.delete("/schedules/{call_id}")
async def cancel_call_schedule(call_id: int, db: Session = Depends(get_db)):
    """Cancel a scheduled call"""
    call_schedule = db.query(CallSchedule).filter(CallSchedule.id == call_id).first()
    
    if not call_schedule:
        raise HTTPException(status_code=404, detail="Call schedule not found")
    
    db.delete(call_schedule)
    db.commit()
    
    return {"message": "Call schedule cancelled"}

@router.get("/pending-calls")
async def get_pending_calls(db: Session = Depends(get_db)):
    """Get calls that should be executed now"""
    current_time = datetime.now()
    
    pending_calls = db.query(CallSchedule).filter(
        CallSchedule.scheduled_time <= current_time,
        CallSchedule.status == "scheduled"
    ).all()
    
    return {
        "count": len(pending_calls),
        "calls": [
            {
                "id": call.id,
                "phone_number": call.phone_number,
                "customer_name": call.customer_name,
                "scheduled_time": call.scheduled_time,
                "call_type": call.call_type
            }
            for call in pending_calls
        ]
    }
