from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
from app.database import get_db
from app.models.crm import Customer, CustomerInteraction, Opportunity
from app.models.core import User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/crm", tags=["CRM"])

# Customer Models
class CustomerCreate(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    gender: Optional[str] = None
    occupation: Optional[str] = None
    income_range: Optional[str] = None
    customer_type: str = "individual"
    tags: Optional[List[str]] = None
    notes: Optional[str] = None

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    gender: Optional[str] = None
    occupation: Optional[str] = None
    income_range: Optional[str] = None
    status: Optional[str] = None
    customer_type: Optional[str] = None
    risk_level: Optional[str] = None
    tags: Optional[List[str]] = None
    notes: Optional[str] = None

class CustomerResponse(BaseModel):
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

# Interaction Models
class InteractionCreate(BaseModel):
    customer_id: int
    interaction_type: str
    direction: str = "inbound"
    subject: Optional[str] = None
    description: Optional[str] = None
    outcome: Optional[str] = None
    duration_minutes: Optional[int] = None
    channel: Optional[str] = None
    agent_name: Optional[str] = None
    follow_up_required: bool = False
    follow_up_date: Optional[datetime] = None

class InteractionResponse(BaseModel):
    id: int
    customer_id: int
    interaction_type: str
    direction: str
    subject: Optional[str]
    description: Optional[str]
    outcome: Optional[str]
    duration_minutes: Optional[int]
    status: str
    channel: Optional[str]
    agent_name: Optional[str]
    follow_up_required: bool
    follow_up_date: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

# Opportunity Models
class OpportunityCreate(BaseModel):
    customer_id: int
    title: str
    description: Optional[str] = None
    product_type: Optional[str] = None
    estimated_value: Optional[float] = None
    probability: float = 0.5
    stage: str = "prospecting"
    expected_close_date: Optional[datetime] = None
    assigned_to: Optional[str] = None
    source: Optional[str] = None

class OpportunityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    product_type: Optional[str] = None
    estimated_value: Optional[float] = None
    probability: Optional[float] = None
    stage: Optional[str] = None
    status: Optional[str] = None
    expected_close_date: Optional[datetime] = None
    actual_close_date: Optional[datetime] = None
    assigned_to: Optional[str] = None

class OpportunityResponse(BaseModel):
    id: int
    customer_id: int
    opportunity_code: Optional[str]
    title: str
    description: Optional[str]
    product_type: Optional[str]
    estimated_value: Optional[float]
    probability: float
    stage: str
    status: str
    expected_close_date: Optional[datetime]
    actual_close_date: Optional[datetime]
    assigned_to: Optional[str]
    source: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Customer Endpoints
@router.post("/customers", response_model=CustomerResponse)
async def create_customer(
    customer_data: CustomerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new customer"""
    
    # Generate customer code
    customer_count = db.query(Customer).count()
    customer_code = f"CUST{customer_count + 1:06d}"
    
    customer = Customer(
        customer_code=customer_code,
        name=customer_data.name,
        email=customer_data.email,
        phone=customer_data.phone,
        address=customer_data.address,
        date_of_birth=customer_data.date_of_birth,
        gender=customer_data.gender,
        occupation=customer_data.occupation,
        income_range=customer_data.income_range,
        customer_type=customer_data.customer_type,
        tags=customer_data.tags,
        notes=customer_data.notes
    )
    
    db.add(customer)
    db.commit()
    db.refresh(customer)
    
    return customer

@router.get("/customers", response_model=List[CustomerResponse])
async def get_customers(
    status: Optional[str] = None,
    customer_type: Optional[str] = None,
    risk_level: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get customers with filtering"""
    
    query = db.query(Customer)
    
    if status:
        query = query.filter(Customer.status == status)
    if customer_type:
        query = query.filter(Customer.customer_type == customer_type)
    if risk_level:
        query = query.filter(Customer.risk_level == risk_level)
    if search:
        query = query.filter(
            (Customer.name.ilike(f"%{search}%")) |
            (Customer.email.ilike(f"%{search}%")) |
            (Customer.phone.ilike(f"%{search}%"))
        )
    
    return query.order_by(desc(Customer.created_at)).offset(offset).limit(limit).all()

@router.get("/customers/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific customer"""
    
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer

@router.put("/customers/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update customer"""
    
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    for field, value in customer_data.dict(exclude_unset=True).items():
        setattr(customer, field, value)
    
    customer.updated_at = datetime.now()
    db.commit()
    db.refresh(customer)
    
    return customer

# Interaction Endpoints
@router.post("/interactions", response_model=InteractionResponse)
async def create_interaction(
    interaction_data: InteractionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create customer interaction"""
    
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == interaction_data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    interaction = CustomerInteraction(
        customer_id=interaction_data.customer_id,
        interaction_type=interaction_data.interaction_type,
        direction=interaction_data.direction,
        subject=interaction_data.subject,
        description=interaction_data.description,
        outcome=interaction_data.outcome,
        duration_minutes=interaction_data.duration_minutes,
        channel=interaction_data.channel,
        agent_name=interaction_data.agent_name or current_user.full_name,
        follow_up_required=interaction_data.follow_up_required,
        follow_up_date=interaction_data.follow_up_date
    )
    
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    
    return interaction

@router.get("/customers/{customer_id}/interactions", response_model=List[InteractionResponse])
async def get_customer_interactions(
    customer_id: int,
    interaction_type: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get customer interactions"""
    
    query = db.query(CustomerInteraction).filter(CustomerInteraction.customer_id == customer_id)
    
    if interaction_type:
        query = query.filter(CustomerInteraction.interaction_type == interaction_type)
    
    return query.order_by(desc(CustomerInteraction.created_at)).limit(limit).all()

# Opportunity Endpoints
@router.post("/opportunities", response_model=OpportunityResponse)
async def create_opportunity(
    opportunity_data: OpportunityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create sales opportunity"""
    
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == opportunity_data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Generate opportunity code
    opp_count = db.query(Opportunity).count()
    opportunity_code = f"OPP{opp_count + 1:06d}"
    
    opportunity = Opportunity(
        customer_id=opportunity_data.customer_id,
        opportunity_code=opportunity_code,
        title=opportunity_data.title,
        description=opportunity_data.description,
        product_type=opportunity_data.product_type,
        estimated_value=opportunity_data.estimated_value,
        probability=opportunity_data.probability,
        stage=opportunity_data.stage,
        expected_close_date=opportunity_data.expected_close_date,
        assigned_to=opportunity_data.assigned_to or current_user.full_name,
        source=opportunity_data.source
    )
    
    db.add(opportunity)
    db.commit()
    db.refresh(opportunity)
    
    return opportunity

@router.get("/opportunities", response_model=List[OpportunityResponse])
async def get_opportunities(
    stage: Optional[str] = None,
    status: Optional[str] = None,
    assigned_to: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get opportunities"""
    
    query = db.query(Opportunity)
    
    if stage:
        query = query.filter(Opportunity.stage == stage)
    if status:
        query = query.filter(Opportunity.status == status)
    if assigned_to:
        query = query.filter(Opportunity.assigned_to == assigned_to)
    
    return query.order_by(desc(Opportunity.created_at)).limit(limit).all()

@router.put("/opportunities/{opportunity_id}", response_model=OpportunityResponse)
async def update_opportunity(
    opportunity_id: int,
    opportunity_data: OpportunityUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update opportunity"""
    
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    for field, value in opportunity_data.dict(exclude_unset=True).items():
        setattr(opportunity, field, value)
    
    opportunity.updated_at = datetime.now()
    db.commit()
    db.refresh(opportunity)
    
    return opportunity

# CRM Analytics
@router.get("/analytics/dashboard")
async def get_crm_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get CRM dashboard analytics"""
    
    # Customer stats
    total_customers = db.query(Customer).count()
    active_customers = db.query(Customer).filter(Customer.status == "active").count()
    new_customers_this_month = db.query(Customer).filter(
        Customer.created_at >= datetime.now().replace(day=1)
    ).count()
    
    # Opportunity stats
    total_opportunities = db.query(Opportunity).count()
    open_opportunities = db.query(Opportunity).filter(Opportunity.status == "open").count()
    total_pipeline_value = db.query(func.sum(Opportunity.estimated_value)).filter(
        Opportunity.status == "open"
    ).scalar() or 0
    
    # Interaction stats
    total_interactions = db.query(CustomerInteraction).count()
    interactions_this_week = db.query(CustomerInteraction).filter(
        CustomerInteraction.created_at >= datetime.now() - timedelta(days=7)
    ).count()
    
    return {
        "customers": {
            "total": total_customers,
            "active": active_customers,
            "new_this_month": new_customers_this_month
        },
        "opportunities": {
            "total": total_opportunities,
            "open": open_opportunities,
            "pipeline_value": total_pipeline_value
        },
        "interactions": {
            "total": total_interactions,
            "this_week": interactions_this_week
        }
    }
