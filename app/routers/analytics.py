from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
from app.database import get_db
from app.models.core import Conversation, Message, Bot, User
from app.models.call_schedule import CallSchedule
from app.routers.auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])

class ConversationStats(BaseModel):
    total_conversations: int
    active_conversations: int
    completed_conversations: int
    failed_conversations: int
    average_duration: float
    total_duration: int

class BotPerformance(BaseModel):
    bot_id: int
    bot_name: str
    total_calls: int
    successful_calls: int
    success_rate: float
    average_duration: float

class DailyStats(BaseModel):
    date: str
    conversations: int
    messages: int
    average_duration: float

class CallVolumeStats(BaseModel):
    scheduled_calls: int
    completed_calls: int
    failed_calls: int
    pending_calls: int
    success_rate: float

@router.get("/overview", response_model=ConversationStats)
async def get_overview_stats(
    days: int = 30,
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get overview statistics"""
    
    # Date filter
    start_date = datetime.now() - timedelta(days=days)
    
    # Base query
    query = db.query(Conversation).filter(Conversation.started_at >= start_date)
    
    if current_user.role != "admin":
        query = query.join(Bot).filter(Bot.owner_id == current_user.id)
    
    conversations = query.all()
    
    total = len(conversations)
    active = len([c for c in conversations if c.status == "active"])
    completed = len([c for c in conversations if c.status == "completed"])
    failed = len([c for c in conversations if c.status == "failed"])
    
    # Calculate average duration
    completed_conversations = [c for c in conversations if c.duration_seconds]
    avg_duration = sum(c.duration_seconds for c in completed_conversations) / len(completed_conversations) if completed_conversations else 0
    total_duration = sum(c.duration_seconds for c in completed_conversations if c.duration_seconds)
    
    return ConversationStats(
        total_conversations=total,
        active_conversations=active,
        completed_conversations=completed,
        failed_conversations=failed,
        average_duration=avg_duration,
        total_duration=total_duration
    )

@router.get("/bot-performance", response_model=List[BotPerformance])
async def get_bot_performance(
    days: int = 30,
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get bot performance statistics"""
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Query conversations grouped by bot
    query = db.query(
        Bot.id,
        Bot.name,
        func.count(Conversation.id).label('total_calls'),
        func.count(func.nullif(Conversation.status != 'completed', True)).label('successful_calls'),
        func.avg(Conversation.duration_seconds).label('avg_duration')
    ).outerjoin(Conversation).filter(
        Conversation.started_at >= start_date
    ).group_by(Bot.id, Bot.name)
    
    if current_user.role != "admin":
        query = query.filter(Bot.owner_id == current_user.id)
    
    results = query.all()
    
    performance_data = []
    for result in results:
        success_rate = (result.successful_calls / result.total_calls * 100) if result.total_calls > 0 else 0
        
        performance_data.append(BotPerformance(
            bot_id=result.id,
            bot_name=result.name,
            total_calls=result.total_calls or 0,
            successful_calls=result.successful_calls or 0,
            success_rate=success_rate,
            average_duration=result.avg_duration or 0
        ))
    
    return performance_data

@router.get("/daily-stats", response_model=List[DailyStats])
async def get_daily_stats(
    days: int = 7,
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get daily statistics"""
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Query daily conversation stats
    conv_query = db.query(
        func.date(Conversation.started_at).label('date'),
        func.count(Conversation.id).label('conversations'),
        func.avg(Conversation.duration_seconds).label('avg_duration')
    ).filter(Conversation.started_at >= start_date)
    
    if current_user.role != "admin":
        conv_query = conv_query.join(Bot).filter(Bot.owner_id == current_user.id)
    
    conv_results = conv_query.group_by(func.date(Conversation.started_at)).all()
    
    # Query daily message stats
    msg_query = db.query(
        func.date(Message.timestamp).label('date'),
        func.count(Message.id).label('messages')
    ).join(Conversation).filter(Message.timestamp >= start_date)
    
    if current_user.role != "admin":
        msg_query = msg_query.join(Bot).filter(Bot.owner_id == current_user.id)
    
    msg_results = msg_query.group_by(func.date(Message.timestamp)).all()
    
    # Combine results
    daily_stats = []
    for conv_result in conv_results:
        # Find matching message count
        msg_count = 0
        for msg_result in msg_results:
            if msg_result.date == conv_result.date:
                msg_count = msg_result.messages
                break
        
        daily_stats.append(DailyStats(
            date=conv_result.date.isoformat(),
            conversations=conv_result.conversations,
            messages=msg_count,
            average_duration=conv_result.avg_duration or 0
        ))
    
    return daily_stats

@router.get("/call-volume", response_model=CallVolumeStats)
async def get_call_volume_stats(
    days: int = 30,
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get call volume statistics"""
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Query call schedules
    calls = db.query(CallSchedule).filter(CallSchedule.created_at >= start_date).all()
    
    scheduled = len(calls)
    completed = len([c for c in calls if c.status == "completed"])
    failed = len([c for c in calls if c.status == "failed"])
    pending = len([c for c in calls if c.status == "scheduled"])
    
    success_rate = (completed / scheduled * 100) if scheduled > 0 else 0
    
    return CallVolumeStats(
        scheduled_calls=scheduled,
        completed_calls=completed,
        failed_calls=failed,
        pending_calls=pending,
        success_rate=success_rate
    )

@router.get("/top-customers")
async def get_top_customers(
    limit: int = 10,
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get top customers by call frequency"""
    
    query = db.query(
        Conversation.customer_phone,
        Conversation.customer_name,
        func.count(Conversation.id).label('call_count'),
        func.sum(Conversation.duration_seconds).label('total_duration')
    ).filter(Conversation.customer_phone.isnot(None))
    
    if current_user.role != "admin":
        query = query.join(Bot).filter(Bot.owner_id == current_user.id)
    
    results = query.group_by(
        Conversation.customer_phone, 
        Conversation.customer_name
    ).order_by(desc('call_count')).limit(limit).all()
    
    return [
        {
            "phone": result.customer_phone,
            "name": result.customer_name,
            "call_count": result.call_count,
            "total_duration": result.total_duration or 0
        }
        for result in results
    ]
