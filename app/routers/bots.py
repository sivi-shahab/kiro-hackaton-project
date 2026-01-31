from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.models.core import Bot, User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/bots", tags=["Bot Management"])

class BotCreate(BaseModel):
    name: str
    description: Optional[str] = None
    bot_type: str = "customer_service"
    configuration: Optional[dict] = None

class BotUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    bot_type: Optional[str] = None
    configuration: Optional[dict] = None

class BotResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    owner_id: int
    status: str
    bot_type: str
    configuration: Optional[dict]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

@router.post("/", response_model=BotResponse)
async def create_bot(bot_data: BotCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create a new bot"""
    
    default_config = {
        "voice_settings": {
            "language": "id-ID",
            "voice_type": "female",
            "speed": 1.0
        },
        "conversation_flow": {
            "greeting": "Halo, terima kasih telah menghubungi kami.",
            "max_duration": 300,
            "retry_attempts": 3
        },
        "integration": {
            "crm_enabled": False,
            "webhook_url": None
        }
    }
    
    bot = Bot(
        name=bot_data.name,
        description=bot_data.description,
        owner_id=current_user.id,
        bot_type=bot_data.bot_type,
        configuration=bot_data.configuration or default_config
    )
    
    db.add(bot)
    db.commit()
    db.refresh(bot)
    
    return bot

@router.get("/", response_model=List[BotResponse])
async def get_bots(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get user's bots"""
    
    if current_user.role == "admin":
        return db.query(Bot).all()
    else:
        return db.query(Bot).filter(Bot.owner_id == current_user.id).all()

@router.get("/{bot_id}", response_model=BotResponse)
async def get_bot(bot_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get specific bot"""
    
    bot = db.query(Bot).filter(Bot.id == bot_id).first()
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    if bot.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    return bot

@router.put("/{bot_id}", response_model=BotResponse)
async def update_bot(bot_id: int, bot_data: BotUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Update bot"""
    
    bot = db.query(Bot).filter(Bot.id == bot_id).first()
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    if bot.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Update fields
    for field, value in bot_data.dict(exclude_unset=True).items():
        setattr(bot, field, value)
    
    bot.updated_at = datetime.now()
    db.commit()
    db.refresh(bot)
    
    return bot

@router.delete("/{bot_id}")
async def delete_bot(bot_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Delete bot"""
    
    bot = db.query(Bot).filter(Bot.id == bot_id).first()
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    if bot.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    db.delete(bot)
    db.commit()
    
    return {"message": "Bot deleted successfully"}

@router.post("/{bot_id}/activate")
async def activate_bot(bot_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Activate bot for calls"""
    
    bot = db.query(Bot).filter(Bot.id == bot_id).first()
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    if bot.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    bot.status = "active"
    bot.updated_at = datetime.now()
    db.commit()
    
    return {"message": "Bot activated successfully", "status": "active"}

@router.post("/{bot_id}/deactivate")
async def deactivate_bot(bot_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Deactivate bot"""
    
    bot = db.query(Bot).filter(Bot.id == bot_id).first()
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    if bot.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    bot.status = "inactive"
    bot.updated_at = datetime.now()
    db.commit()
    
    return {"message": "Bot deactivated successfully", "status": "inactive"}
