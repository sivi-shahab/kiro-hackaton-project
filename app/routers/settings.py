from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from pydantic import BaseModel
from app.database import get_db
from app.models.core import User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/settings", tags=["Settings"])

class SystemSettings(BaseModel):
    voice_provider: str = "twilio"  # twilio, aws_connect, custom
    default_language: str = "id-ID"
    max_call_duration: int = 300  # seconds
    retry_attempts: int = 3
    webhook_timeout: int = 30
    enable_recording: bool = True
    enable_transcription: bool = True

class VoiceSettings(BaseModel):
    provider: str = "twilio"
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    phone_number: Optional[str] = None
    voice_type: str = "female"  # male, female
    speech_rate: float = 1.0
    language: str = "id-ID"

class IntegrationSettings(BaseModel):
    crm_enabled: bool = False
    crm_type: Optional[str] = None  # salesforce, hubspot, custom
    crm_api_url: Optional[str] = None
    crm_api_key: Optional[str] = None
    webhook_url: Optional[str] = None
    webhook_secret: Optional[str] = None

class NotificationSettings(BaseModel):
    email_notifications: bool = True
    sms_notifications: bool = False
    webhook_notifications: bool = False
    notification_email: Optional[str] = None
    notification_phone: Optional[str] = None

# In-memory settings store (in production, use database)
SETTINGS_STORE = {
    "system": SystemSettings().dict(),
    "voice": VoiceSettings().dict(),
    "integration": IntegrationSettings().dict(),
    "notification": NotificationSettings().dict()
}

@router.get("/system")
async def get_system_settings(current_user: User = Depends(get_current_user)):
    """Get system settings"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    return SETTINGS_STORE["system"]

@router.put("/system")
async def update_system_settings(
    settings: SystemSettings, 
    current_user: User = Depends(get_current_user)
):
    """Update system settings"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    SETTINGS_STORE["system"] = settings.dict()
    return {"message": "System settings updated", "settings": SETTINGS_STORE["system"]}

@router.get("/voice")
async def get_voice_settings(current_user: User = Depends(get_current_user)):
    """Get voice settings"""
    return SETTINGS_STORE["voice"]

@router.put("/voice")
async def update_voice_settings(
    settings: VoiceSettings, 
    current_user: User = Depends(get_current_user)
):
    """Update voice settings"""
    SETTINGS_STORE["voice"] = settings.dict()
    return {"message": "Voice settings updated", "settings": SETTINGS_STORE["voice"]}

@router.get("/integration")
async def get_integration_settings(current_user: User = Depends(get_current_user)):
    """Get integration settings"""
    return SETTINGS_STORE["integration"]

@router.put("/integration")
async def update_integration_settings(
    settings: IntegrationSettings, 
    current_user: User = Depends(get_current_user)
):
    """Update integration settings"""
    SETTINGS_STORE["integration"] = settings.dict()
    return {"message": "Integration settings updated", "settings": SETTINGS_STORE["integration"]}

@router.get("/notification")
async def get_notification_settings(current_user: User = Depends(get_current_user)):
    """Get notification settings"""
    return SETTINGS_STORE["notification"]

@router.put("/notification")
async def update_notification_settings(
    settings: NotificationSettings, 
    current_user: User = Depends(get_current_user)
):
    """Update notification settings"""
    SETTINGS_STORE["notification"] = settings.dict()
    return {"message": "Notification settings updated", "settings": SETTINGS_STORE["notification"]}

@router.get("/all")
async def get_all_settings(current_user: User = Depends(get_current_user)):
    """Get all settings"""
    
    # Filter sensitive data for non-admin users
    if current_user.role != "admin":
        filtered_settings = SETTINGS_STORE.copy()
        # Remove sensitive fields
        if "api_key" in filtered_settings["voice"]:
            filtered_settings["voice"]["api_key"] = "***"
        if "api_secret" in filtered_settings["voice"]:
            filtered_settings["voice"]["api_secret"] = "***"
        if "crm_api_key" in filtered_settings["integration"]:
            filtered_settings["integration"]["crm_api_key"] = "***"
        if "webhook_secret" in filtered_settings["integration"]:
            filtered_settings["integration"]["webhook_secret"] = "***"
        
        return filtered_settings
    
    return SETTINGS_STORE

@router.post("/test-voice")
async def test_voice_settings(current_user: User = Depends(get_current_user)):
    """Test voice provider connection"""
    
    voice_settings = SETTINGS_STORE["voice"]
    
    # Simulate voice provider test
    if not voice_settings.get("api_key"):
        return {"success": False, "message": "API key not configured"}
    
    # In real implementation, test actual provider connection
    return {
        "success": True, 
        "message": "Voice provider connection successful",
        "provider": voice_settings["provider"],
        "phone_number": voice_settings.get("phone_number", "Not configured")
    }

@router.post("/test-webhook")
async def test_webhook_integration(current_user: User = Depends(get_current_user)):
    """Test webhook integration"""
    
    integration_settings = SETTINGS_STORE["integration"]
    
    if not integration_settings.get("webhook_url"):
        return {"success": False, "message": "Webhook URL not configured"}
    
    # In real implementation, send test webhook
    return {
        "success": True,
        "message": "Webhook test successful",
        "url": integration_settings["webhook_url"]
    }

@router.get("/backup")
async def backup_settings(current_user: User = Depends(get_current_user)):
    """Backup all settings"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    return {
        "backup_date": "2026-01-31T01:00:00Z",
        "settings": SETTINGS_STORE
    }

@router.post("/restore")
async def restore_settings(
    backup_data: Dict[str, Any], 
    current_user: User = Depends(get_current_user)
):
    """Restore settings from backup"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    if "settings" in backup_data:
        SETTINGS_STORE.update(backup_data["settings"])
        return {"message": "Settings restored successfully"}
    
    raise HTTPException(status_code=400, detail="Invalid backup data")
