from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.models.core import Conversation, Message, Bot, User
from app.routers.auth import get_current_user
import json

router = APIRouter(prefix="/conversations", tags=["Conversations"])

class ConversationCreate(BaseModel):
    bot_id: int
    customer_phone: str
    customer_name: Optional[str] = None

class MessageCreate(BaseModel):
    conversation_id: int
    sender_type: str  # bot, customer
    content: str

class ConversationResponse(BaseModel):
    id: int
    bot_id: int
    customer_phone: str
    customer_name: Optional[str]
    status: str
    started_at: datetime
    ended_at: Optional[datetime]
    duration_seconds: Optional[int]

    class Config:
        from_attributes = True

class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    sender_type: str
    content: str
    timestamp: datetime

    class Config:
        from_attributes = True

@router.post("/", response_model=ConversationResponse)
async def create_conversation(
    conv_data: ConversationCreate, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Start a new conversation"""
    
    # Verify bot exists and user has access
    bot = db.query(Bot).filter(Bot.id == conv_data.bot_id).first()
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    if bot.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    conversation = Conversation(
        bot_id=conv_data.bot_id,
        user_id=current_user.id,
        customer_phone=conv_data.customer_phone,
        customer_name=conv_data.customer_name
    )
    
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    
    return conversation

@router.get("/", response_model=List[ConversationResponse])
async def get_conversations(
    bot_id: Optional[int] = None,
    status: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get conversations"""
    
    query = db.query(Conversation)
    
    if current_user.role != "admin":
        query = query.join(Bot).filter(Bot.owner_id == current_user.id)
    
    if bot_id:
        query = query.filter(Conversation.bot_id == bot_id)
    
    if status:
        query = query.filter(Conversation.status == status)
    
    return query.limit(limit).all()

@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: int, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get specific conversation"""
    
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Check access
    if current_user.role != "admin":
        bot = db.query(Bot).filter(Bot.id == conversation.bot_id).first()
        if bot.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied")
    
    return conversation

@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_conversation_messages(
    conversation_id: int, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Get messages in conversation"""
    
    # Verify access to conversation
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    if current_user.role != "admin":
        bot = db.query(Bot).filter(Bot.id == conversation.bot_id).first()
        if bot.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied")
    
    messages = db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.timestamp).all()
    return messages

@router.post("/messages", response_model=MessageResponse)
async def create_message(
    message_data: MessageCreate, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Add message to conversation"""
    
    # Verify access to conversation
    conversation = db.query(Conversation).filter(Conversation.id == message_data.conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    if current_user.role != "admin":
        bot = db.query(Bot).filter(Bot.id == conversation.bot_id).first()
        if bot.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied")
    
    message = Message(
        conversation_id=message_data.conversation_id,
        sender_type=message_data.sender_type,
        content=message_data.content
    )
    
    db.add(message)
    db.commit()
    db.refresh(message)
    
    return message

@router.put("/{conversation_id}/end")
async def end_conversation(
    conversation_id: int, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """End a conversation"""
    
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    if current_user.role != "admin":
        bot = db.query(Bot).filter(Bot.id == conversation.bot_id).first()
        if bot.owner_id != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied")
    
    if conversation.status == "completed":
        raise HTTPException(status_code=400, detail="Conversation already ended")
    
    conversation.status = "completed"
    conversation.ended_at = datetime.now()
    
    # Calculate duration
    if conversation.started_at:
        duration = (conversation.ended_at - conversation.started_at).total_seconds()
        conversation.duration_seconds = int(duration)
    
    db.commit()
    
    return {"message": "Conversation ended", "duration_seconds": conversation.duration_seconds}

# WebSocket for real-time chat
@router.websocket("/{conversation_id}/ws")
async def websocket_endpoint(websocket: WebSocket, conversation_id: int):
    await websocket.accept()
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Echo back (in real implementation, process with bot)
            response = {
                "type": "message",
                "sender": "bot",
                "content": f"Bot response to: {message_data.get('content', '')}",
                "timestamp": datetime.now().isoformat()
            }
            
            await websocket.send_text(json.dumps(response))
            
    except WebSocketDisconnect:
        pass
