from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.use_cases import AuthUseCase, CustomerUseCase, VoiceCallUseCase, AudioProcessingUseCase, DictionaryUseCase
from app.infrastructure.database.repositories import SqlAlchemyUnitOfWork
from app.infrastructure.external import GeminiService, VoiceCallService, FileStorageService, AuthService
import os

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5433/talkbot_db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency Providers
@lru_cache()
def get_gemini_service() -> GeminiService:
    return GeminiService()

@lru_cache()
def get_voice_call_service() -> VoiceCallService:
    return VoiceCallService()

@lru_cache()
def get_file_storage_service() -> FileStorageService:
    return FileStorageService()

@lru_cache()
def get_auth_service() -> AuthService:
    return AuthService()

def get_unit_of_work() -> SqlAlchemyUnitOfWork:
    return SqlAlchemyUnitOfWork(SessionLocal)

# Use Case Dependencies
def get_auth_use_case() -> AuthUseCase:
    return AuthUseCase(
        uow=get_unit_of_work(),
        auth_service=get_auth_service()
    )

def get_customer_use_case() -> CustomerUseCase:
    return CustomerUseCase(
        uow=get_unit_of_work()
    )

def get_voice_call_use_case() -> VoiceCallUseCase:
    return VoiceCallUseCase(
        uow=get_unit_of_work(),
        voice_service=get_voice_call_service(),
        gemini_service=get_gemini_service()
    )

def get_audio_processing_use_case() -> AudioProcessingUseCase:
    return AudioProcessingUseCase(
        uow=get_unit_of_work(),
        gemini_service=get_gemini_service(),
        file_storage=get_file_storage_service()
    )

def get_dictionary_use_case() -> DictionaryUseCase:
    return DictionaryUseCase(
        uow=get_unit_of_work()
    )
