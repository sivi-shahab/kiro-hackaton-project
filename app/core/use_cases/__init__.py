from typing import Optional, List, Dict, Any
from datetime import datetime
from app.core.entities import User, Customer, CallSchedule, AudioProcessing, Dictionary, DictionaryEntry
from app.core.interfaces import (
    IUnitOfWork, IAuthService, IGeminiService, IVoiceCallService, 
    IFileStorageService, INotificationService
)
from app.shared.exceptions import (
    UserNotFoundError, InvalidCredentialsError, DuplicateUserError,
    CustomerNotFoundError, CallScheduleNotFoundError, AudioProcessingError
)

class AuthUseCase:
    def __init__(self, uow: IUnitOfWork, auth_service: IAuthService):
        self.uow = uow
        self.auth_service = auth_service
    
    async def register_user(
        self, 
        username: str, 
        email: str, 
        password: str, 
        full_name: Optional[str] = None,
        role: str = "user"
    ) -> User:
        async with self.uow:
            # Check if user exists
            existing_user = await self.uow.users.get_by_username(username)
            if existing_user:
                raise DuplicateUserError(f"Username '{username}' already exists")
            
            existing_email = await self.uow.users.get_by_email(email)
            if existing_email:
                raise DuplicateUserError(f"Email '{email}' already exists")
            
            # Create user
            password_hash = self.auth_service.hash_password(password)
            user = User(
                username=username,
                email=email,
                password_hash=password_hash,
                full_name=full_name,
                role=role
            )
            
            created_user = await self.uow.users.create(user)
            await self.uow.commit()
            
            return created_user
    
    async def login_user(self, username: str, password: str) -> Dict[str, Any]:
        async with self.uow:
            user = await self.auth_service.authenticate_user(username, password)
            if not user:
                raise InvalidCredentialsError("Invalid username or password")
            
            if not user.is_active:
                raise InvalidCredentialsError("User account is disabled")
            
            access_token = await self.auth_service.create_access_token(user)
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "user": user
            }
    
    async def get_current_user(self, token: str) -> User:
        user = await self.auth_service.verify_token(token)
        if not user:
            raise InvalidCredentialsError("Invalid or expired token")
        return user

class CustomerUseCase:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow
    
    async def create_customer(
        self,
        name: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        customer_type: str = "individual"
    ) -> Customer:
        async with self.uow:
            # Generate customer code
            customers = await self.uow.customers.list_with_filters(limit=1000)
            customer_code = f"CUST{len(customers) + 1:06d}"
            
            customer = Customer(
                customer_code=customer_code,
                name=name,
                email=email,
                phone=phone,
                address=address,
                customer_type=customer_type
            )
            
            created_customer = await self.uow.customers.create(customer)
            await self.uow.commit()
            
            return created_customer
    
    async def get_customer(self, customer_id: int) -> Customer:
        async with self.uow:
            customer = await self.uow.customers.get_by_id(customer_id)
            if not customer:
                raise CustomerNotFoundError(f"Customer with ID {customer_id} not found")
            return customer
    
    async def update_customer(self, customer_id: int, **updates) -> Customer:
        async with self.uow:
            customer = await self.uow.customers.get_by_id(customer_id)
            if not customer:
                raise CustomerNotFoundError(f"Customer with ID {customer_id} not found")
            
            # Update fields
            for field, value in updates.items():
                if hasattr(customer, field) and value is not None:
                    setattr(customer, field, value)
            
            customer.updated_at = datetime.now()
            updated_customer = await self.uow.customers.update(customer)
            await self.uow.commit()
            
            return updated_customer
    
    async def list_customers(
        self,
        status: Optional[str] = None,
        customer_type: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Customer]:
        async with self.uow:
            return await self.uow.customers.list_with_filters(
                status=status,
                customer_type=customer_type,
                search=search,
                limit=limit,
                offset=offset
            )

class VoiceCallUseCase:
    def __init__(self, uow: IUnitOfWork, voice_service: IVoiceCallService, gemini_service: IGeminiService):
        self.uow = uow
        self.voice_service = voice_service
        self.gemini_service = gemini_service
    
    async def schedule_call(
        self,
        phone_number: str,
        scheduled_time: datetime,
        customer_name: Optional[str] = None,
        call_type: str = "reminder",
        script_template: Optional[str] = None,
        max_retries: int = 3
    ) -> CallSchedule:
        async with self.uow:
            # Validate scheduled time
            if scheduled_time <= datetime.now():
                raise ValueError("Scheduled time must be in the future")
            
            # Default script
            if not script_template:
                script_template = f"Hello {customer_name or 'valued customer'}, this is an automated call from our system."
            
            call_schedule = CallSchedule(
                phone_number=phone_number,
                scheduled_time=scheduled_time,
                customer_name=customer_name,
                call_type=call_type,
                script_template=script_template,
                max_retries=max_retries
            )
            
            created_schedule = await self.uow.call_schedules.create(call_schedule)
            await self.uow.commit()
            
            return created_schedule
    
    async def execute_call(self, schedule_id: int) -> Dict[str, Any]:
        async with self.uow:
            call_schedule = await self.uow.call_schedules.get_by_id(schedule_id)
            if not call_schedule:
                raise CallScheduleNotFoundError(f"Call schedule with ID {schedule_id} not found")
            
            if call_schedule.status == "completed":
                raise ValueError("Call already completed")
            
            # Execute call
            result = await self.voice_service.make_call(call_schedule)
            
            # Update status
            if result["success"]:
                call_schedule.status = "completed"
                call_schedule.completed_at = datetime.now()
            else:
                call_schedule.retry_count += 1
                if call_schedule.retry_count >= call_schedule.max_retries:
                    call_schedule.status = "failed"
                else:
                    call_schedule.status = "scheduled"
            
            await self.uow.call_schedules.update(call_schedule)
            await self.uow.commit()
            
            return result
    
    async def get_pending_calls(self) -> List[CallSchedule]:
        async with self.uow:
            return await self.uow.call_schedules.get_pending_calls()

class AudioProcessingUseCase:
    def __init__(
        self, 
        uow: IUnitOfWork, 
        gemini_service: IGeminiService, 
        file_storage: IFileStorageService
    ):
        self.uow = uow
        self.gemini_service = gemini_service
        self.file_storage = file_storage
    
    async def upload_and_process_audio(
        self,
        filename: str,
        file_content: bytes,
        metadata: Optional[Dict] = None
    ) -> AudioProcessing:
        async with self.uow:
            # Save file
            file_path = await self.file_storage.save_file(file_content, filename)
            
            # Create processing record
            file_ext = filename.split('.')[-1].lower()
            if file_ext not in ['wav', 'mp3', 'm4a']:
                raise AudioProcessingError("Unsupported audio format")
            
            audio_processing = AudioProcessing(
                filename=filename,
                file_size=len(file_content),
                file_type=file_ext
            )
            
            created_processing = await self.uow.audio_processing.create(audio_processing)
            await self.uow.commit()
            
            # Start background processing
            await self._process_audio_pipeline(created_processing.id, file_path)
            
            return created_processing
    
    async def _process_audio_pipeline(self, processing_id: int, file_path: str):
        """Background audio processing pipeline"""
        async with self.uow:
            processing = await self.uow.audio_processing.get_by_id(processing_id)
            if not processing:
                return
            
            try:
                # Update status
                processing.status = "processing"
                processing.pipeline_stage = "transcription"
                await self.uow.audio_processing.update(processing)
                await self.uow.commit()
                
                # Gemini transcription
                transcription_result = await self.gemini_service.transcribe_audio(file_path)
                if not transcription_result["success"]:
                    raise AudioProcessingError("Transcription failed")
                
                processing.transcription_text = transcription_result["transcription"]
                processing.pipeline_stage = "compliance"
                await self.uow.audio_processing.update(processing)
                await self.uow.commit()
                
                # Compliance check
                compliance_result = await self.gemini_service.check_compliance(
                    processing.transcription_text
                )
                processing.compliance_score = compliance_result["compliance_score"]
                processing.compliance_issues = compliance_result
                
                # Enhancement
                processing.pipeline_stage = "enhancement"
                enhancement_result = await self.gemini_service.enhance_transcription(
                    processing.transcription_text
                )
                processing.redacted_text = enhancement_result["enhanced_text"]
                
                # Complete
                processing.status = "completed"
                processing.completed_at = datetime.now()
                await self.uow.audio_processing.update(processing)
                await self.uow.commit()
                
            except Exception as e:
                processing.status = "failed"
                processing.error_message = str(e)
                await self.uow.audio_processing.update(processing)
                await self.uow.commit()

class DictionaryUseCase:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow
    
    async def create_dictionary(
        self,
        name: str,
        category: str = "general",
        language: str = "id-ID",
        description: Optional[str] = None,
        priority: int = 1
    ) -> Dictionary:
        async with self.uow:
            dictionary = Dictionary(
                name=name,
                category=category,
                language=language,
                description=description,
                priority=priority
            )
            
            created_dictionary = await self.uow.dictionaries.create(dictionary)
            await self.uow.commit()
            
            return created_dictionary
    
    async def add_dictionary_entry(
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
        confidence_boost: float = 0.1
    ) -> DictionaryEntry:
        async with self.uow:
            # Verify dictionary exists
            dictionary = await self.uow.dictionaries.get_by_id(dictionary_id)
            if not dictionary:
                raise ValueError(f"Dictionary with ID {dictionary_id} not found")
            
            # Check for duplicate
            existing = await self.uow.dictionary_entries.get_by_word(dictionary_id, word)
            if existing:
                raise ValueError(f"Word '{word}' already exists in dictionary")
            
            entry = DictionaryEntry(
                dictionary_id=dictionary_id,
                word=word,
                pronunciation=pronunciation,
                definition=definition,
                context_tags=context_tags,
                usage_examples=usage_examples,
                synonyms=synonyms,
                common_mishears=common_mishears,
                word_type=word_type,
                correction_weight=correction_weight,
                confidence_boost=confidence_boost
            )
            
            created_entry = await self.uow.dictionary_entries.create(entry)
            
            # Update dictionary word count
            dictionary.word_count += 1
            dictionary.updated_at = datetime.now()
            await self.uow.dictionaries.update(dictionary)
            
            await self.uow.commit()
            
            return created_entry
