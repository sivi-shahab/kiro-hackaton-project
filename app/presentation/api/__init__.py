from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List
from app.core.use_cases import AuthUseCase, CustomerUseCase, VoiceCallUseCase, AudioProcessingUseCase, DictionaryUseCase
from app.presentation.schemas import (
    UserCreateSchema, UserLoginSchema, TokenSchema, UserResponseSchema,
    CustomerCreateSchema, CustomerUpdateSchema, CustomerResponseSchema,
    CallScheduleCreateSchema, CallScheduleResponseSchema,
    AudioUploadSchema, AudioProcessingResponseSchema,
    DictionaryCreateSchema, DictionaryResponseSchema,
    DictionaryEntryCreateSchema, DictionaryEntryResponseSchema,
    ErrorResponseSchema, SuccessResponseSchema
)
from app.shared.exceptions import (
    TalkBotError, ValidationError, NotFoundError, AuthenticationError,
    DuplicateError, ProcessingError
)
from app.infrastructure.dependencies import (
    get_auth_use_case, get_customer_use_case, get_voice_call_use_case,
    get_audio_processing_use_case, get_dictionary_use_case
)

security = HTTPBearer()

# Authentication Controller
class AuthController:
    def __init__(self):
        self.router = APIRouter(prefix="/auth", tags=["Authentication"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route(
            "/register",
            self.register,
            methods=["POST"],
            response_model=UserResponseSchema,
            status_code=status.HTTP_201_CREATED
        )
        self.router.add_api_route(
            "/login",
            self.login,
            methods=["POST"],
            response_model=TokenSchema
        )
        self.router.add_api_route(
            "/me",
            self.get_current_user,
            methods=["GET"],
            response_model=UserResponseSchema
        )
    
    async def register(
        self,
        user_data: UserCreateSchema,
        auth_use_case: AuthUseCase = Depends(get_auth_use_case)
    ):
        try:
            user = await auth_use_case.register_user(
                username=user_data.username,
                email=user_data.email,
                password=user_data.password,
                full_name=user_data.full_name,
                role=user_data.role
            )
            return user
        except DuplicateError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=str(e))
    
    async def login(
        self,
        login_data: UserLoginSchema,
        auth_use_case: AuthUseCase = Depends(get_auth_use_case)
    ):
        try:
            result = await auth_use_case.login_user(
                username=login_data.username,
                password=login_data.password
            )
            return result
        except AuthenticationError as e:
            raise HTTPException(status_code=401, detail=str(e))
    
    async def get_current_user(
        self,
        credentials: HTTPAuthorizationCredentials = Depends(security),
        auth_use_case: AuthUseCase = Depends(get_auth_use_case)
    ):
        try:
            user = await auth_use_case.get_current_user(credentials.credentials)
            return user
        except AuthenticationError as e:
            raise HTTPException(status_code=401, detail=str(e))

# Customer Controller
class CustomerController:
    def __init__(self):
        self.router = APIRouter(prefix="/customers", tags=["Customer Management"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route(
            "/",
            self.create_customer,
            methods=["POST"],
            response_model=CustomerResponseSchema,
            status_code=status.HTTP_201_CREATED
        )
        self.router.add_api_route(
            "/",
            self.list_customers,
            methods=["GET"],
            response_model=List[CustomerResponseSchema]
        )
        self.router.add_api_route(
            "/{customer_id}",
            self.get_customer,
            methods=["GET"],
            response_model=CustomerResponseSchema
        )
        self.router.add_api_route(
            "/{customer_id}",
            self.update_customer,
            methods=["PUT"],
            response_model=CustomerResponseSchema
        )
    
    async def create_customer(
        self,
        customer_data: CustomerCreateSchema,
        customer_use_case: CustomerUseCase = Depends(get_customer_use_case)
    ):
        try:
            customer = await customer_use_case.create_customer(
                name=customer_data.name,
                email=customer_data.email,
                phone=customer_data.phone,
                address=customer_data.address,
                customer_type=customer_data.customer_type
            )
            return customer
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=str(e))
    
    async def list_customers(
        self,
        status: str = None,
        customer_type: str = None,
        search: str = None,
        limit: int = 50,
        offset: int = 0,
        customer_use_case: CustomerUseCase = Depends(get_customer_use_case)
    ):
        customers = await customer_use_case.list_customers(
            status=status,
            customer_type=customer_type,
            search=search,
            limit=limit,
            offset=offset
        )
        return customers
    
    async def get_customer(
        self,
        customer_id: int,
        customer_use_case: CustomerUseCase = Depends(get_customer_use_case)
    ):
        try:
            customer = await customer_use_case.get_customer(customer_id)
            return customer
        except NotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
    
    async def update_customer(
        self,
        customer_id: int,
        customer_data: CustomerUpdateSchema,
        customer_use_case: CustomerUseCase = Depends(get_customer_use_case)
    ):
        try:
            customer = await customer_use_case.update_customer(
                customer_id, **customer_data.dict(exclude_unset=True)
            )
            return customer
        except NotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))

# Voice Call Controller
class VoiceCallController:
    def __init__(self):
        self.router = APIRouter(prefix="/voice-call", tags=["Voice Call Management"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route(
            "/schedule",
            self.schedule_call,
            methods=["POST"],
            response_model=CallScheduleResponseSchema,
            status_code=status.HTTP_201_CREATED
        )
        self.router.add_api_route(
            "/schedules/{schedule_id}/execute",
            self.execute_call,
            methods=["POST"],
            response_model=SuccessResponseSchema
        )
        self.router.add_api_route(
            "/schedules",
            self.list_schedules,
            methods=["GET"],
            response_model=List[CallScheduleResponseSchema]
        )
        self.router.add_api_route(
            "/pending-calls",
            self.get_pending_calls,
            methods=["GET"],
            response_model=List[CallScheduleResponseSchema]
        )
    
    async def schedule_call(
        self,
        call_data: CallScheduleCreateSchema,
        voice_call_use_case: VoiceCallUseCase = Depends(get_voice_call_use_case)
    ):
        try:
            call_schedule = await voice_call_use_case.schedule_call(
                phone_number=call_data.phone_number,
                scheduled_time=call_data.scheduled_time,
                customer_name=call_data.customer_name,
                call_type=call_data.call_type,
                script_template=call_data.script_template,
                max_retries=call_data.max_retries
            )
            return call_schedule
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=str(e))
    
    async def execute_call(
        self,
        schedule_id: int,
        voice_call_use_case: VoiceCallUseCase = Depends(get_voice_call_use_case)
    ):
        try:
            result = await voice_call_use_case.execute_call(schedule_id)
            return SuccessResponseSchema(message="Call executed successfully", data=result)
        except NotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except ProcessingError as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    async def get_pending_calls(
        self,
        voice_call_use_case: VoiceCallUseCase = Depends(get_voice_call_use_case)
    ):
        calls = await voice_call_use_case.get_pending_calls()
        return calls
    
    async def list_schedules(
        self,
        status: str = None,
        limit: int = 50,
        voice_call_use_case: VoiceCallUseCase = Depends(get_voice_call_use_case)
    ):
        # Mock implementation - would use use case
        return []
    
    async def get_schedule(
        self,
        schedule_id: int,
        voice_call_use_case: VoiceCallUseCase = Depends(get_voice_call_use_case)
    ):
        # Mock implementation - would use use case
        return CallScheduleResponseSchema(
            id=schedule_id,
            phone_number="+628123456789",
            customer_name="Test Customer",
            scheduled_time=datetime.now(),
            call_type="reminder",
            status="scheduled",
            retry_count=0,
            created_at=datetime.now()
        )

# Audio Processing Controller
class AudioProcessingController:
    def __init__(self):
        self.router = APIRouter(prefix="/audio-processing", tags=["Audio Processing"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route(
            "/upload",
            self.upload_audio,
            methods=["POST"],
            response_model=AudioProcessingResponseSchema,
            status_code=status.HTTP_201_CREATED
        )
        self.router.add_api_route(
            "/jobs",
            self.list_jobs,
            methods=["GET"],
            response_model=List[AudioProcessingResponseSchema]
        )
        self.router.add_api_route(
            "/jobs/{job_id}",
            self.get_job,
            methods=["GET"],
            response_model=AudioProcessingResponseSchema
        )
    
    async def upload_audio(
        self,
        audio_data: AudioUploadSchema,
        audio_use_case: AudioProcessingUseCase = Depends(get_audio_processing_use_case)
    ):
        try:
            import base64
            file_content = base64.b64decode(audio_data.audio_base64)
            
            processing = await audio_use_case.upload_and_process_audio(
                filename=audio_data.filename,
                file_content=file_content,
                metadata=audio_data.metadata
            )
            return processing
        except ProcessingError as e:
            raise HTTPException(status_code=500, detail=str(e))
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=str(e))
    
    async def list_jobs(
        self,
        status: str = None,
        limit: int = 50
    ):
        # Mock implementation
        return []
    
    async def get_job(
        self,
        job_id: int
    ):
        # Mock implementation
        return AudioProcessingResponseSchema(
            id=job_id,
            filename="test.wav",
            file_size=1024,
            status="completed",
            pipeline_stage="synthesis",
            transcription_text="Test transcription",
            compliance_score=85.5,
            processing_time=12.3,
            created_at=datetime.now(),
            completed_at=datetime.now()
        )

# Dictionary Controller
class DictionaryController:
    def __init__(self):
        self.router = APIRouter(prefix="/dictionary", tags=["Dictionary Management"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route(
            "/dictionaries",
            self.create_dictionary,
            methods=["POST"],
            response_model=DictionaryResponseSchema,
            status_code=status.HTTP_201_CREATED
        )
        self.router.add_api_route(
            "/dictionaries",
            self.list_dictionaries,
            methods=["GET"],
            response_model=List[DictionaryResponseSchema]
        )
        self.router.add_api_route(
            "/entries",
            self.add_dictionary_entry,
            methods=["POST"],
            response_model=DictionaryEntryResponseSchema,
            status_code=status.HTTP_201_CREATED
        )
        self.router.add_api_route(
            "/dictionaries/{dict_id}/entries",
            self.list_entries,
            methods=["GET"],
            response_model=List[DictionaryEntryResponseSchema]
        )
    
    async def create_dictionary(
        self,
        dict_data: DictionaryCreateSchema,
        dictionary_use_case: DictionaryUseCase = Depends(get_dictionary_use_case)
    ):
        try:
            dictionary = await dictionary_use_case.create_dictionary(
                name=dict_data.name,
                category=dict_data.category,
                language=dict_data.language,
                description=dict_data.description,
                priority=dict_data.priority
            )
            return dictionary
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=str(e))
    
    async def add_dictionary_entry(
        self,
        entry_data: DictionaryEntryCreateSchema,
        dictionary_use_case: DictionaryUseCase = Depends(get_dictionary_use_case)
    ):
        try:
            entry = await dictionary_use_case.add_dictionary_entry(
                dictionary_id=entry_data.dictionary_id,
                word=entry_data.word,
                pronunciation=entry_data.pronunciation,
                definition=entry_data.definition,
                context_tags=entry_data.context_tags,
                usage_examples=entry_data.usage_examples,
                synonyms=entry_data.synonyms,
                common_mishears=entry_data.common_mishears,
                word_type=entry_data.word_type,
                correction_weight=entry_data.correction_weight,
                confidence_boost=entry_data.confidence_boost
            )
            return entry
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=str(e))
        except NotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
    
    async def list_dictionaries(
        self,
        category: str = None,
        language: str = None
    ):
        # Mock implementation
        return []
    
    async def list_entries(
        self,
        dict_id: int,
        word_type: str = None,
        search: str = None,
        limit: int = 100
    ):
        # Mock implementation
        return []

# Live Monitoring Controller
class LiveMonitoringController:
    def __init__(self):
        self.router = APIRouter(prefix="/live-monitoring", tags=["Live Monitoring"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/status", self.get_status, methods=["GET"])
    
    async def get_status(self):
        return {"status": "operational", "active_connections": 0}

# CRM Controller  
class CRMController:
    def __init__(self):
        self.router = APIRouter(prefix="/crm", tags=["CRM"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/analytics/dashboard", self.get_dashboard, methods=["GET"])
    
    async def get_dashboard(self):
        return {"customers": {"total": 0}, "opportunities": {"total": 0}}

# RAG Controller
class RAGController:
    def __init__(self):
        self.router = APIRouter(prefix="/rag", tags=["RAG Knowledge"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/stats", self.get_stats, methods=["GET"])
    
    async def get_stats(self):
        return {"documents": {"total": 0}, "chunks": {"total": 0}}

# Analytics Controller
class AnalyticsController:
    def __init__(self):
        self.router = APIRouter(prefix="/analytics", tags=["Analytics"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/overview", self.get_overview, methods=["GET"])
    
    async def get_overview(self):
        return {"total_conversations": 0, "active_conversations": 0}

# Audit Controller
class AuditController:
    def __init__(self):
        self.router = APIRouter(prefix="/audit", tags=["Audit"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/logs", self.get_logs, methods=["GET"])
    
    async def get_logs(self):
        return []

# RAG Controller
class RAGController:
    def __init__(self):
        self.router = APIRouter(prefix="/rag", tags=["RAG Knowledge"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/knowledge-bases", self.create_knowledge_base, methods=["POST"])
        self.router.add_api_route("/knowledge-bases", self.list_knowledge_bases, methods=["GET"])
        self.router.add_api_route("/documents/upload", self.upload_document, methods=["POST"])
        self.router.add_api_route("/documents", self.list_documents, methods=["GET"])
        self.router.add_api_route("/query", self.rag_query, methods=["POST"])
        self.router.add_api_route("/stats", self.get_stats, methods=["GET"])
    
    async def create_knowledge_base(self, kb_data: dict):
        return {"id": 1, "name": kb_data.get("name", "Test KB"), "status": "created"}
    
    async def list_knowledge_bases(self):
        return []
    
    async def upload_document(self, doc_data: dict):
        return {"id": 1, "filename": doc_data.get("filename", "test.pdf"), "status": "uploaded"}
    
    async def list_documents(self, status: str = None):
        return []
    
    async def rag_query(self, query_data: dict):
        return {"id": 1, "enhanced_result": "Enhanced result", "confidence_score": 0.85}
    
    async def get_stats(self):
        return {"documents": {"total": 0}, "chunks": {"total": 0}}

# CRM Controller  
class CRMController:
    def __init__(self):
        self.router = APIRouter(prefix="/crm", tags=["CRM"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/customers", self.create_crm_customer, methods=["POST"])
        self.router.add_api_route("/customers", self.list_crm_customers, methods=["GET"])
        self.router.add_api_route("/customers/{customer_id}", self.get_crm_customer, methods=["GET"])
        self.router.add_api_route("/interactions", self.create_interaction, methods=["POST"])
        self.router.add_api_route("/opportunities", self.create_opportunity, methods=["POST"])
        self.router.add_api_route("/opportunities", self.list_opportunities, methods=["GET"])
        self.router.add_api_route("/analytics/dashboard", self.get_dashboard, methods=["GET"])
    
    async def create_crm_customer(self, customer_data: dict):
        return {"id": 1, "customer_code": "CUST000001", "name": customer_data.get("name", "Test")}
    
    async def list_crm_customers(self, status: str = None, limit: int = 50):
        return []
    
    async def get_crm_customer(self, customer_id: int):
        return {"id": customer_id, "name": "Test Customer", "status": "active"}
    
    async def create_interaction(self, interaction_data: dict):
        return {"id": 1, "customer_id": interaction_data.get("customer_id", 1), "status": "completed"}
    
    async def create_opportunity(self, opportunity_data: dict):
        return {"id": 1, "title": opportunity_data.get("title", "New Opportunity"), "status": "open"}
    
    async def list_opportunities(self, stage: str = None, limit: int = 50):
        return []
    
    async def get_dashboard(self):
        return {"customers": {"total": 0}, "opportunities": {"total": 0}}

# Recording Controller
class RecordingController:
    def __init__(self):
        self.router = APIRouter(prefix="/recording", tags=["Recording Management"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/sessions", self.create_session, methods=["POST"])
        self.router.add_api_route("/sessions", self.list_sessions, methods=["GET"])
        self.router.add_api_route("/sessions/{session_id}", self.get_session, methods=["GET"])
        self.router.add_api_route("/sessions/{session_id}", self.update_session, methods=["PUT"])
        self.router.add_api_route("/sessions/{session_id}/start", self.start_recording, methods=["POST"])
        self.router.add_api_route("/sessions/{session_id}/stop", self.stop_recording, methods=["POST"])
        self.router.add_api_route("/sessions/{session_id}/upload", self.upload_audio, methods=["POST"])
    
    async def create_session(self, session_data: dict):
        import uuid
        session_id = str(uuid.uuid4())
        return {
            "id": 1,
            "session_id": session_id,
            "is_recording": False,
            "duration": 0.0,
            "process_step": 0,
            "status": "IDLE",
            "created_at": datetime.now().isoformat()
        }
    
    async def list_sessions(self, status: str = None, limit: int = 50):
        return []
    
    async def get_session(self, session_id: str):
        return {
            "id": 1,
            "session_id": session_id,
            "is_recording": False,
            "duration": 0.0,
            "process_step": 0,
            "status": "IDLE",
            "processing_stage": None,
            "transcription_result": None,
            "created_at": datetime.now().isoformat()
        }
    
    async def update_session(self, session_id: str, update_data: dict):
        return {
            "id": 1,
            "session_id": session_id,
            "is_recording": update_data.get("is_recording", False),
            "duration": update_data.get("duration", 0.0),
            "process_step": update_data.get("process_step", 0),
            "status": update_data.get("status", "IDLE"),
            "processing_stage": update_data.get("processing_stage"),
            "updated_at": datetime.now().isoformat()
        }
    
    async def start_recording(self, session_id: str):
        return {
            "message": "Recording started",
            "session_id": session_id,
            "start_time": datetime.now().isoformat()
        }
    
    async def stop_recording(self, session_id: str):
        return {
            "message": "Recording stopped",
            "session_id": session_id,
            "duration": 30.5,
            "status": "PROCESSING"
        }
    
    async def upload_audio(self, session_id: str, upload_data: dict):
        return {
            "message": "Audio uploaded, processing started",
            "session_id": session_id,
            "process_step": 1,
            "processing_stage": "audio_upload"
        }
    if isinstance(exc, NotFoundError):
        raise HTTPException(status_code=404, detail=str(exc))
    elif isinstance(exc, AuthenticationError):
        raise HTTPException(status_code=401, detail=str(exc))
    elif isinstance(exc, ValidationError):
        raise HTTPException(status_code=422, detail=str(exc))
    elif isinstance(exc, DuplicateError):
        raise HTTPException(status_code=400, detail=str(exc))
    elif isinstance(exc, ProcessingError):
        raise HTTPException(status_code=500, detail=str(exc))
    else:
        raise HTTPException(status_code=500, detail="Internal server error")
        return HTTPException(status_code=500, detail="Internal server error")
