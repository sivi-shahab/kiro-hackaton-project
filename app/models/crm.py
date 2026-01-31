from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_code = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100))
    phone = Column(String(20))
    address = Column(Text)
    
    # Customer details
    date_of_birth = Column(DateTime)
    gender = Column(String(10))
    occupation = Column(String(100))
    income_range = Column(String(50))
    
    # Status & classification
    status = Column(String(20), default="active")  # active, inactive, blocked
    customer_type = Column(String(30), default="individual")  # individual, corporate
    risk_level = Column(String(20), default="low")  # low, medium, high
    
    # Metadata
    tags = Column(JSON)  # Custom tags
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    
    # Relationships
    interactions = relationship("CustomerInteraction", back_populates="customer")
    opportunities = relationship("Opportunity", back_populates="customer")

class CustomerInteraction(Base):
    __tablename__ = "customer_interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    interaction_type = Column(String(50), nullable=False)  # call, email, meeting, chat
    direction = Column(String(20), default="inbound")  # inbound, outbound
    
    # Interaction details
    subject = Column(String(200))
    description = Column(Text)
    outcome = Column(String(100))
    duration_minutes = Column(Integer)
    
    # Status & follow-up
    status = Column(String(30), default="completed")  # scheduled, completed, cancelled
    follow_up_required = Column(Boolean, default=False)
    follow_up_date = Column(DateTime)
    
    # Metadata
    channel = Column(String(50))  # phone, email, whatsapp, web
    agent_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)
    
    # Relationships
    customer = relationship("Customer", back_populates="interactions")

class Opportunity(Base):
    __tablename__ = "opportunities"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    opportunity_code = Column(String(50), unique=True)
    
    # Opportunity details
    title = Column(String(200), nullable=False)
    description = Column(Text)
    product_type = Column(String(100))
    estimated_value = Column(Float)
    probability = Column(Float, default=0.5)  # 0.0 to 1.0
    
    # Status & timeline
    stage = Column(String(50), default="prospecting")  # prospecting, qualification, proposal, negotiation, closed_won, closed_lost
    status = Column(String(20), default="open")  # open, won, lost
    expected_close_date = Column(DateTime)
    actual_close_date = Column(DateTime)
    
    # Assignment
    assigned_to = Column(String(100))
    
    # Metadata
    source = Column(String(50))  # website, referral, cold_call, marketing
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    
    # Relationships
    customer = relationship("Customer", back_populates="opportunities")
