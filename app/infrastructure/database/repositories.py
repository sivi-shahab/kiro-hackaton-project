from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from app.core.entities import User, Customer, CallSchedule, AudioProcessing, Dictionary, DictionaryEntry, Document, AuditLog
from app.core.interfaces import (
    IUserRepository, ICustomerRepository, ICallScheduleRepository, 
    IAudioProcessingRepository, IDictionaryRepository, IDictionaryEntryRepository,
    IDocumentRepository, IAuditLogRepository, IUnitOfWork
)
from app.infrastructure.database.models import (
    UserModel, CustomerModel, CallScheduleModel, AudioProcessingModel,
    DictionaryModel, DictionaryEntryModel, DocumentModel, AuditLogModel
)

class UserRepository(IUserRepository):
    def __init__(self, session: Session):
        self.session = session
    
    async def create(self, user: User) -> User:
        db_user = UserModel(
            username=user.username,
            email=user.email,
            password_hash=user.password_hash,
            full_name=user.full_name,
            role=user.role,
            is_active=user.is_active
        )
        self.session.add(db_user)
        self.session.flush()
        user.id = db_user.id
        return user
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        db_user = self.session.query(UserModel).filter(UserModel.id == user_id).first()
        if not db_user:
            return None
        return self._to_entity(db_user)
    
    async def get_by_username(self, username: str) -> Optional[User]:
        db_user = self.session.query(UserModel).filter(UserModel.username == username).first()
        if not db_user:
            return None
        return self._to_entity(db_user)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        db_user = self.session.query(UserModel).filter(UserModel.email == email).first()
        if not db_user:
            return None
        return self._to_entity(db_user)
    
    async def update(self, user: User) -> User:
        db_user = self.session.query(UserModel).filter(UserModel.id == user.id).first()
        if db_user:
            db_user.username = user.username
            db_user.email = user.email
            db_user.password_hash = user.password_hash
            db_user.full_name = user.full_name
            db_user.role = user.role
            db_user.is_active = user.is_active
            db_user.updated_at = user.updated_at
        return user
    
    async def list_all(self) -> List[User]:
        db_users = self.session.query(UserModel).all()
        return [self._to_entity(db_user) for db_user in db_users]
    
    def _to_entity(self, db_user: UserModel) -> User:
        user = User(
            username=db_user.username,
            email=db_user.email,
            password_hash=db_user.password_hash,
            full_name=db_user.full_name,
            role=db_user.role,
            is_active=db_user.is_active,
            id=db_user.id
        )
        user.created_at = db_user.created_at
        user.updated_at = db_user.updated_at
        return user

class CustomerRepository(ICustomerRepository):
    def __init__(self, session: Session):
        self.session = session
    
    async def create(self, customer: Customer) -> Customer:
        db_customer = CustomerModel(
            customer_code=customer.customer_code,
            name=customer.name,
            email=customer.email,
            phone=customer.phone,
            address=customer.address,
            customer_type=customer.customer_type,
            status=customer.status,
            risk_level=customer.risk_level
        )
        self.session.add(db_customer)
        self.session.flush()
        customer.id = db_customer.id
        return customer
    
    async def get_by_id(self, customer_id: int) -> Optional[Customer]:
        db_customer = self.session.query(CustomerModel).filter(CustomerModel.id == customer_id).first()
        if not db_customer:
            return None
        return self._to_entity(db_customer)
    
    async def get_by_code(self, customer_code: str) -> Optional[Customer]:
        db_customer = self.session.query(CustomerModel).filter(CustomerModel.customer_code == customer_code).first()
        if not db_customer:
            return None
        return self._to_entity(db_customer)
    
    async def update(self, customer: Customer) -> Customer:
        db_customer = self.session.query(CustomerModel).filter(CustomerModel.id == customer.id).first()
        if db_customer:
            db_customer.name = customer.name
            db_customer.email = customer.email
            db_customer.phone = customer.phone
            db_customer.address = customer.address
            db_customer.customer_type = customer.customer_type
            db_customer.status = customer.status
            db_customer.risk_level = customer.risk_level
            db_customer.updated_at = customer.updated_at
        return customer
    
    async def list_with_filters(
        self,
        status: Optional[str] = None,
        customer_type: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Customer]:
        query = self.session.query(CustomerModel)
        
        if status:
            query = query.filter(CustomerModel.status == status)
        if customer_type:
            query = query.filter(CustomerModel.customer_type == customer_type)
        if search:
            query = query.filter(
                (CustomerModel.name.ilike(f"%{search}%")) |
                (CustomerModel.email.ilike(f"%{search}%")) |
                (CustomerModel.phone.ilike(f"%{search}%"))
            )
        
        db_customers = query.order_by(desc(CustomerModel.created_at)).offset(offset).limit(limit).all()
        return [self._to_entity(db_customer) for db_customer in db_customers]
    
    def _to_entity(self, db_customer: CustomerModel) -> Customer:
        customer = Customer(
            customer_code=db_customer.customer_code,
            name=db_customer.name,
            email=db_customer.email,
            phone=db_customer.phone,
            address=db_customer.address,
            customer_type=db_customer.customer_type,
            status=db_customer.status,
            risk_level=db_customer.risk_level,
            id=db_customer.id
        )
        customer.created_at = db_customer.created_at
        customer.updated_at = db_customer.updated_at
        return customer

class CallScheduleRepository(ICallScheduleRepository):
    def __init__(self, session: Session):
        self.session = session
    
    async def create(self, call_schedule: CallSchedule) -> CallSchedule:
        db_schedule = CallScheduleModel(
            phone_number=call_schedule.phone_number,
            customer_name=call_schedule.customer_name,
            scheduled_time=call_schedule.scheduled_time,
            call_type=call_schedule.call_type,
            script_template=call_schedule.script_template,
            status=call_schedule.status,
            retry_count=call_schedule.retry_count,
            max_retries=call_schedule.max_retries
        )
        self.session.add(db_schedule)
        self.session.flush()
        call_schedule.id = db_schedule.id
        return call_schedule
    
    async def get_by_id(self, schedule_id: int) -> Optional[CallSchedule]:
        db_schedule = self.session.query(CallScheduleModel).filter(CallScheduleModel.id == schedule_id).first()
        if not db_schedule:
            return None
        return self._to_entity(db_schedule)
    
    async def update(self, call_schedule: CallSchedule) -> CallSchedule:
        db_schedule = self.session.query(CallScheduleModel).filter(CallScheduleModel.id == call_schedule.id).first()
        if db_schedule:
            db_schedule.phone_number = call_schedule.phone_number
            db_schedule.customer_name = call_schedule.customer_name
            db_schedule.scheduled_time = call_schedule.scheduled_time
            db_schedule.call_type = call_schedule.call_type
            db_schedule.script_template = call_schedule.script_template
            db_schedule.status = call_schedule.status
            db_schedule.retry_count = call_schedule.retry_count
            db_schedule.max_retries = call_schedule.max_retries
            db_schedule.completed_at = call_schedule.completed_at
        return call_schedule
    
    async def delete(self, schedule_id: int) -> bool:
        db_schedule = self.session.query(CallScheduleModel).filter(CallScheduleModel.id == schedule_id).first()
        if db_schedule:
            self.session.delete(db_schedule)
            return True
        return False
    
    async def get_pending_calls(self) -> List[CallSchedule]:
        current_time = datetime.now()
        db_schedules = self.session.query(CallScheduleModel).filter(
            CallScheduleModel.scheduled_time <= current_time,
            CallScheduleModel.status == "scheduled"
        ).all()
        return [self._to_entity(db_schedule) for db_schedule in db_schedules]
    
    async def list_with_filters(
        self,
        status: Optional[str] = None,
        limit: int = 50
    ) -> List[CallSchedule]:
        query = self.session.query(CallScheduleModel)
        
        if status:
            query = query.filter(CallScheduleModel.status == status)
        
        db_schedules = query.order_by(desc(CallScheduleModel.created_at)).limit(limit).all()
        return [self._to_entity(db_schedule) for db_schedule in db_schedules]
    
    def _to_entity(self, db_schedule: CallScheduleModel) -> CallSchedule:
        call_schedule = CallSchedule(
            phone_number=db_schedule.phone_number,
            scheduled_time=db_schedule.scheduled_time,
            customer_name=db_schedule.customer_name,
            call_type=db_schedule.call_type,
            script_template=db_schedule.script_template,
            status=db_schedule.status,
            retry_count=db_schedule.retry_count,
            max_retries=db_schedule.max_retries,
            id=db_schedule.id
        )
        call_schedule.created_at = db_schedule.created_at
        call_schedule.completed_at = db_schedule.completed_at
        return call_schedule

class SqlAlchemyUnitOfWork(IUnitOfWork):
    def __init__(self, session_factory):
        self.session_factory = session_factory
        self.session = None
    
    async def __aenter__(self):
        self.session = self.session_factory()
        self.users = UserRepository(self.session)
        self.customers = CustomerRepository(self.session)
        self.call_schedules = CallScheduleRepository(self.session)
        # Add other repositories...
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.rollback()
        self.session.close()
    
    async def commit(self):
        self.session.commit()
    
    async def rollback(self):
        self.session.rollback()
