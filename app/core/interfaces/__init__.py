from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, Protocol
from datetime import datetime
from app.core.entities import (
    User, Customer, CallSchedule, AudioProcessing, 
    Dictionary, DictionaryEntry, Document, AuditLog
)

# Repository Interfaces
class IUserRepository(ABC):
    @abstractmethod
    async def create(self, user: User) -> User:
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        pass
    
    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        pass
    
    @abstractmethod
    async def update(self, user: User) -> User:
        pass
    
    @abstractmethod
    async def list_all(self) -> List[User]:
        pass

class ICustomerRepository(ABC):
    @abstractmethod
    async def create(self, customer: Customer) -> Customer:
        pass
    
    @abstractmethod
    async def get_by_id(self, customer_id: int) -> Optional[Customer]:
        pass
    
    @abstractmethod
    async def get_by_code(self, customer_code: str) -> Optional[Customer]:
        pass
    
    @abstractmethod
    async def update(self, customer: Customer) -> Customer:
        pass
    
    @abstractmethod
    async def list_with_filters(
        self, 
        status: Optional[str] = None,
        customer_type: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Customer]:
        pass

class ICallScheduleRepository(ABC):
    @abstractmethod
    async def create(self, call_schedule: CallSchedule) -> CallSchedule:
        pass
    
    @abstractmethod
    async def get_by_id(self, schedule_id: int) -> Optional[CallSchedule]:
        pass
    
    @abstractmethod
    async def update(self, call_schedule: CallSchedule) -> CallSchedule:
        pass
    
    @abstractmethod
    async def delete(self, schedule_id: int) -> bool:
        pass
    
    @abstractmethod
    async def get_pending_calls(self) -> List[CallSchedule]:
        pass
    
    @abstractmethod
    async def list_with_filters(
        self,
        status: Optional[str] = None,
        limit: int = 50
    ) -> List[CallSchedule]:
        pass

class IAudioProcessingRepository(ABC):
    @abstractmethod
    async def create(self, audio_processing: AudioProcessing) -> AudioProcessing:
        pass
    
    @abstractmethod
    async def get_by_id(self, processing_id: int) -> Optional[AudioProcessing]:
        pass
    
    @abstractmethod
    async def update(self, audio_processing: AudioProcessing) -> AudioProcessing:
        pass
    
    @abstractmethod
    async def list_with_filters(
        self,
        status: Optional[str] = None,
        limit: int = 50
    ) -> List[AudioProcessing]:
        pass

class IDictionaryRepository(ABC):
    @abstractmethod
    async def create(self, dictionary: Dictionary) -> Dictionary:
        pass
    
    @abstractmethod
    async def get_by_id(self, dictionary_id: int) -> Optional[Dictionary]:
        pass
    
    @abstractmethod
    async def update(self, dictionary: Dictionary) -> Dictionary:
        pass
    
    @abstractmethod
    async def list_with_filters(
        self,
        category: Optional[str] = None,
        language: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[Dictionary]:
        pass

class IDictionaryEntryRepository(ABC):
    @abstractmethod
    async def create(self, entry: DictionaryEntry) -> DictionaryEntry:
        pass
    
    @abstractmethod
    async def get_by_word(self, dictionary_id: int, word: str) -> Optional[DictionaryEntry]:
        pass
    
    @abstractmethod
    async def list_by_dictionary(
        self,
        dictionary_id: int,
        word_type: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 100
    ) -> List[DictionaryEntry]:
        pass

class IDocumentRepository(ABC):
    @abstractmethod
    async def create(self, document: Document) -> Document:
        pass
    
    @abstractmethod
    async def get_by_id(self, document_id: int) -> Optional[Document]:
        pass
    
    @abstractmethod
    async def update(self, document: Document) -> Document:
        pass
    
    @abstractmethod
    async def list_with_filters(
        self,
        status: Optional[str] = None,
        limit: int = 50
    ) -> List[Document]:
        pass

class IAuditLogRepository(ABC):
    @abstractmethod
    async def create(self, audit_log: AuditLog) -> AuditLog:
        pass
    
    @abstractmethod
    async def get_by_id(self, log_id: int) -> Optional[AuditLog]:
        pass
    
    @abstractmethod
    async def list_with_filters(
        self,
        action: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[AuditLog]:
        pass

# External Service Interfaces
class IGeminiService(ABC):
    @abstractmethod
    async def transcribe_audio(self, audio_path: str, context: Optional[str] = None) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def enhance_transcription(self, text: str, context: Optional[str] = None) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def check_compliance(self, text: str, context: Optional[str] = None) -> Dict[str, Any]:
        pass

class IVoiceCallService(ABC):
    @abstractmethod
    async def make_call(self, call_schedule: CallSchedule) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def get_call_status(self, call_id: str) -> Dict[str, Any]:
        pass

class IFileStorageService(ABC):
    @abstractmethod
    async def save_file(self, file_content: bytes, filename: str) -> str:
        pass
    
    @abstractmethod
    async def get_file(self, file_path: str) -> bytes:
        pass
    
    @abstractmethod
    async def delete_file(self, file_path: str) -> bool:
        pass

class INotificationService(ABC):
    @abstractmethod
    async def send_email(self, to: str, subject: str, body: str) -> bool:
        pass
    
    @abstractmethod
    async def send_sms(self, phone: str, message: str) -> bool:
        pass

# Authentication Interface
class IAuthService(ABC):
    @abstractmethod
    async def authenticate_user(self, username: str, password: str) -> Optional[User]:
        pass
    
    @abstractmethod
    async def create_access_token(self, user: User) -> str:
        pass
    
    @abstractmethod
    async def verify_token(self, token: str) -> Optional[User]:
        pass
    
    @abstractmethod
    def hash_password(self, password: str) -> str:
        pass
    
    @abstractmethod
    def verify_password(self, password: str, hashed: str) -> bool:
        pass

# Unit of Work Interface
class IUnitOfWork(ABC):
    users: IUserRepository
    customers: ICustomerRepository
    call_schedules: ICallScheduleRepository
    audio_processing: IAudioProcessingRepository
    dictionaries: IDictionaryRepository
    dictionary_entries: IDictionaryEntryRepository
    documents: IDocumentRepository
    audit_logs: IAuditLogRepository
    
    @abstractmethod
    async def __aenter__(self):
        pass
    
    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    @abstractmethod
    async def commit(self):
        pass
    
    @abstractmethod
    async def rollback(self):
        pass
