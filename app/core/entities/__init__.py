from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from datetime import datetime

class Entity:
    """Base entity class"""
    def __init__(self, id: Optional[int] = None):
        self.id = id
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

class User(Entity):
    def __init__(
        self, 
        username: str, 
        email: str, 
        password_hash: str,
        full_name: Optional[str] = None,
        role: str = "user",
        is_active: bool = True,
        id: Optional[int] = None
    ):
        super().__init__(id)
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.full_name = full_name
        self.role = role
        self.is_active = is_active

class Customer(Entity):
    def __init__(
        self,
        customer_code: str,
        name: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        customer_type: str = "individual",
        status: str = "active",
        risk_level: str = "low",
        id: Optional[int] = None
    ):
        super().__init__(id)
        self.customer_code = customer_code
        self.name = name
        self.email = email
        self.phone = phone
        self.address = address
        self.customer_type = customer_type
        self.status = status
        self.risk_level = risk_level

class CallSchedule(Entity):
    def __init__(
        self,
        phone_number: str,
        scheduled_time: datetime,
        customer_name: Optional[str] = None,
        call_type: str = "reminder",
        script_template: Optional[str] = None,
        status: str = "scheduled",
        retry_count: int = 0,
        max_retries: int = 3,
        id: Optional[int] = None
    ):
        super().__init__(id)
        self.phone_number = phone_number
        self.scheduled_time = scheduled_time
        self.customer_name = customer_name
        self.call_type = call_type
        self.script_template = script_template
        self.status = status
        self.retry_count = retry_count
        self.max_retries = max_retries
        self.completed_at: Optional[datetime] = None

class AudioProcessing(Entity):
    def __init__(
        self,
        filename: str,
        file_size: int,
        file_type: str,
        status: str = "uploaded",
        pipeline_stage: str = "preprocessing",
        id: Optional[int] = None
    ):
        super().__init__(id)
        self.filename = filename
        self.file_size = file_size
        self.file_type = file_type
        self.status = status
        self.pipeline_stage = pipeline_stage
        self.transcription_text: Optional[str] = None
        self.compliance_score: Optional[float] = None
        self.compliance_issues: Optional[Dict] = None
        self.pii_detected: Optional[Dict] = None
        self.redacted_text: Optional[str] = None
        self.processing_time: Optional[float] = None
        self.error_message: Optional[str] = None
        self.completed_at: Optional[datetime] = None

class Dictionary(Entity):
    def __init__(
        self,
        name: str,
        category: str = "general",
        language: str = "id-ID",
        description: Optional[str] = None,
        priority: int = 1,
        is_active: bool = True,
        id: Optional[int] = None
    ):
        super().__init__(id)
        self.name = name
        self.category = category
        self.language = language
        self.description = description
        self.priority = priority
        self.is_active = is_active
        self.word_count = 0
        self.usage_count = 0

class DictionaryEntry(Entity):
    def __init__(
        self,
        dictionary_id: int,
        word: str,
        pronunciation: Optional[str] = None,
        definition: Optional[str] = None,
        context_tags: Optional[List[str]] = None,
        usage_examples: Optional[List[str]] = None,
        synonyms: Optional[List[str]] = None,
        common_mishears: Optional[List[str]] = None,
        word_type: Optional[str] = None,
        correction_weight: float = 1.0,
        confidence_boost: float = 0.1,
        is_active: bool = True,
        id: Optional[int] = None
    ):
        super().__init__(id)
        self.dictionary_id = dictionary_id
        self.word = word.lower().strip()
        self.pronunciation = pronunciation
        self.definition = definition
        self.context_tags = context_tags or []
        self.usage_examples = usage_examples or []
        self.synonyms = synonyms or []
        self.common_mishears = common_mishears or []
        self.word_type = word_type
        self.correction_weight = correction_weight
        self.confidence_boost = confidence_boost
        self.is_active = is_active
        self.frequency_score = 0.0

class Document(Entity):
    def __init__(
        self,
        filename: str,
        original_filename: str,
        file_type: str,
        file_size: int,
        status: str = "uploaded",
        processing_stage: str = "extraction",
        id: Optional[int] = None
    ):
        super().__init__(id)
        self.filename = filename
        self.original_filename = original_filename
        self.file_type = file_type
        self.file_size = file_size
        self.status = status
        self.processing_stage = processing_stage
        self.extracted_text: Optional[str] = None
        self.doc_metadata: Optional[Dict] = None
        self.chunk_count = 0
        self.embedding_model: Optional[str] = None
        self.processing_time: Optional[float] = None
        self.error_message: Optional[str] = None
        self.processed_at: Optional[datetime] = None

class AuditLog(Entity):
    def __init__(
        self,
        action: str,
        details: Optional[str] = None,
        meta_data: Optional[Dict] = None,
        timestamp: Optional[datetime] = None,
        id: Optional[int] = None
    ):
        super().__init__(id)
        self.action = action
        self.details = details
        self.meta_data = meta_data or {}
        self.timestamp = timestamp or datetime.now()
