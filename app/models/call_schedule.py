from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class CallSchedule(Base):
    __tablename__ = "call_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), nullable=False)
    customer_name = Column(String(100))
    scheduled_time = Column(DateTime, nullable=False)
    call_type = Column(String(50), default="reminder")  # reminder, survey, follow_up
    script_template = Column(Text)
    status = Column(String(20), default="scheduled")  # scheduled, calling, completed, failed
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.now)
    completed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<CallSchedule(phone='{self.phone_number}', time='{self.scheduled_time}')>"
