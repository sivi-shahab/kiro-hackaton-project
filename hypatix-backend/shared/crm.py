from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text, Date
from sqlalchemy.sql import func
from shared.database import Base

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_code = Column(String, unique=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    company = Column(String)
    industry = Column(String)
    segment = Column(String)  # enterprise, mid-market, smb
    status = Column(String, default="active")  # active, inactive, churned
    acquisition_date = Column(Date)
    last_activity_date = Column(Date)
    total_revenue = Column(Float, default=0.0)
    churn_risk_score = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class CustomerInteraction(Base):
    __tablename__ = "customer_interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, nullable=False)
    interaction_type = Column(String, nullable=False)  # call, email, meeting, support
    subject = Column(String)
    description = Column(Text)
    outcome = Column(String)  # positive, neutral, negative
    interaction_date = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(Integer)

class SalesTransaction(Base):
    __tablename__ = "sales_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, nullable=False)
    product_name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    quantity = Column(Integer, default=1)
    transaction_date = Column(Date, nullable=False)
    sales_rep_id = Column(Integer)
    status = Column(String, default="completed")  # completed, pending, cancelled
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ChurnPrediction(Base):
    __tablename__ = "churn_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, nullable=False)
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)  # low, medium, high, critical
    factors = Column(Text)  # JSON string of contributing factors
    prediction_date = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
