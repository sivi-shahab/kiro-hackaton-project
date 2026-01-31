from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

# Authentication Schemas
class UserCreateSchema(BaseModel):
    username: str
    email: str
    password: str
    full_name: Optional[str] = None
    role: str = "user"

class UserLoginSchema(BaseModel):
    username: str
    password: str

class UserResponseSchema(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class TokenSchema(BaseModel):
    access_token: str
    token_type: str
    user: UserResponseSchema

# Customer Schemas
class CustomerCreateSchema(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    customer_type: str = "individual"

class CustomerUpdateSchema(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    status: Optional[str] = None
    customer_type: Optional[str] = None
    risk_level: Optional[str] = None

class CustomerResponseSchema(BaseModel):
    id: int
    customer_code: str
    name: str
    email: Optional[str]
    phone: Optional[str]
    address: Optional[str]
    status: str
    customer_type: str
    risk_level: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Voice Call Schemas
class CallScheduleCreateSchema(BaseModel):
    phone_number: str
    scheduled_time: datetime
    customer_name: Optional[str] = None
    call_type: str = "reminder"
    script_template: Optional[str] = None
    max_retries: int = 3

class CallScheduleResponseSchema(BaseModel):
    id: int
    phone_number: str
    customer_name: Optional[str]
    scheduled_time: datetime
    call_type: str
    status: str
    retry_count: int
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

# Audio Processing Schemas
class AudioUploadSchema(BaseModel):
    filename: str
    audio_base64: str
    metadata: Optional[Dict[str, Any]] = None

class AudioProcessingResponseSchema(BaseModel):
    id: int
    filename: str
    file_size: int
    status: str
    pipeline_stage: str
    transcription_text: Optional[str]
    compliance_score: Optional[float]
    processing_time: Optional[float]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

# Dictionary Schemas
class DictionaryCreateSchema(BaseModel):
    name: str
    description: Optional[str] = None
    category: str = "general"
    language: str = "id-ID"
    priority: int = 1

class DictionaryResponseSchema(BaseModel):
    id: int
    name: str
    description: Optional[str]
    category: str
    language: str
    is_active: bool
    priority: int
    word_count: int
    usage_count: int
    created_at: datetime

    class Config:
        from_attributes = True

class DictionaryEntryCreateSchema(BaseModel):
    dictionary_id: int
    word: str
    pronunciation: Optional[str] = None
    definition: Optional[str] = None
    context_tags: Optional[List[str]] = None
    usage_examples: Optional[List[str]] = None
    synonyms: Optional[List[str]] = None
    common_mishears: Optional[List[str]] = None
    word_type: Optional[str] = None
    correction_weight: float = 1.0
    confidence_boost: float = 0.1

class DictionaryEntryResponseSchema(BaseModel):
    id: int
    dictionary_id: int
    word: str
    pronunciation: Optional[str]
    definition: Optional[str]
    context_tags: Optional[List[str]]
    usage_examples: Optional[List[str]]
    synonyms: Optional[List[str]]
    common_mishears: Optional[List[str]]
    word_type: Optional[str]
    correction_weight: float
    confidence_boost: float
    frequency_score: float
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Error Response Schema
class ErrorResponseSchema(BaseModel):
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None

# Success Response Schema
class SuccessResponseSchema(BaseModel):
    message: str
    data: Optional[Dict[str, Any]] = None
