from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application
    app_name: str = "Hypatix.AI"
    debug: bool = False
    
    # Database
    database_url: str = "postgresql://user:pass@localhost:5432/hypatix"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # JWT
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Services URLs
    auth_service_url: str = "http://localhost:8001"
    ai_service_url: str = "http://localhost:8002"
    analytics_service_url: str = "http://localhost:8003"
    notifications_service_url: str = "http://localhost:8004"
    files_service_url: str = "http://localhost:8005"
    audit_service_url: str = "http://localhost:8006"
    knowledge_service_url: str = "http://localhost:8007"
    crm_service_url: str = "http://localhost:8008"
    audio_audit_service_url: str = "http://localhost:8009"
    
    # External APIs
    openai_api_key: Optional[str] = None
    
    class Config:
        env_file = ".env"

settings = Settings()
