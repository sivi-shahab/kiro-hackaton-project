from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, and_
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime, date, timedelta
import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import get_db
from shared.auth import get_current_user
from shared.crm import Customer, CustomerInteraction, SalesTransaction, ChurnPrediction
from shared.crm_analytics import ChurnRiskCalculator, SalesForecastEngine
from shared.middleware import add_middleware

# Schemas
class CustomerCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    company: Optional[str] = None
    industry: Optional[str] = None
    segment: str = "smb"

class CustomerResponse(BaseModel):
    id: int
    customer_code: str
    name: str
    email: str
    company: Optional[str]
    segment: str
    status: str
    total_revenue: float
    churn_risk_score: float
    last_activity_date: Optional[date]

class Customer360Response(BaseModel):
    customer: CustomerResponse
    recent_interactions: List[Dict]
    sales_history: List[Dict]
    churn_analysis: Dict
    revenue_summary: Dict

class InteractionCreate(BaseModel):
    customer_id: int
    interaction_type: str
    subject: str
    description: Optional[str] = None
    outcome: str = "neutral"

class SalesTransactionCreate(BaseModel):
    customer_id: int
    product_name: str
    amount: float
    quantity: int = 1
    transaction_date: date

class ChurnRiskResponse(BaseModel):
    customer_id: int
    risk_score: float
    risk_level: str
    factors: Dict
    recommendations: List[str]

# App
app = FastAPI(title="Hypatix.AI CRM Module", version="1.0.0")
add_middleware(app, "crm-service")

churn_calculator = ChurnRiskCalculator()
forecast_engine = SalesForecastEngine()

# Customer Management
@app.post("/customers", response_model=CustomerResponse)
async def create_customer(
    customer: CustomerCreate,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create new customer"""
    
    # Generate customer code
    customer_code = f"CUST{datetime.now().strftime('%Y%m%d')}{customer.name[:3].upper()}"
    
    db_customer = Customer(
        customer_code=customer_code,
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        company=customer.company,
        industry=customer.industry,
        segment=customer.segment,
        acquisition_date=date.today()
    )
    
    db.add(db_customer)
    await db.commit()
    await db.refresh(db_customer)
    
    return db_customer

@app.get("/customers", response_model=List[CustomerResponse])
async def list_customers(
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    segment: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List customers with filters"""
    
    query = select(Customer).order_by(desc(Customer.created_at))
    
    if segment:
        query = query.where(Customer.segment == segment)
    if status:
        query = query.where(Customer.status == status)
    
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

@app.get("/customers/{customer_id}/360", response_model=Customer360Response)
async def get_customer_360(
    customer_id: int,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get comprehensive 360° customer view"""
    
    # Get customer
    customer_query = select(Customer).where(Customer.id == customer_id)
    customer_result = await db.execute(customer_query)
    customer = customer_result.scalar_one_or_none()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Get recent interactions
    interactions_query = select(CustomerInteraction).where(
        CustomerInteraction.customer_id == customer_id
    ).order_by(desc(CustomerInteraction.interaction_date)).limit(10)
    interactions_result = await db.execute(interactions_query)
    interactions = interactions_result.scalars().all()
    
    # Get sales history
    sales_query = select(SalesTransaction).where(
        SalesTransaction.customer_id == customer_id
    ).order_by(desc(SalesTransaction.transaction_date)).limit(20)
    sales_result = await db.execute(sales_query)
    sales = sales_result.scalars().all()
    
    # Calculate churn risk
    churn_data = await _calculate_customer_churn_data(customer_id, db)
    churn_analysis = churn_calculator.calculate_churn_risk(churn_data)
    
    # Revenue summary
    total_revenue = sum([s.amount for s in sales])
    avg_transaction = total_revenue / len(sales) if sales else 0
    
    revenue_summary = {
        "total_revenue": total_revenue,
        "transaction_count": len(sales),
        "avg_transaction_value": avg_transaction,
        "last_purchase_date": sales[0].transaction_date.isoformat() if sales else None
    }
    
    return Customer360Response(
        customer=customer,
        recent_interactions=[{
            "type": i.interaction_type,
            "subject": i.subject,
            "outcome": i.outcome,
            "date": i.interaction_date.isoformat()
        } for i in interactions],
        sales_history=[{
            "product": s.product_name,
            "amount": s.amount,
            "date": s.transaction_date.isoformat()
        } for s in sales],
        churn_analysis=churn_analysis,
        revenue_summary=revenue_summary
    )

# Interactions
@app.post("/interactions")
async def create_interaction(
    interaction: InteractionCreate,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Record customer interaction"""
    
    db_interaction = CustomerInteraction(
        customer_id=interaction.customer_id,
        interaction_type=interaction.interaction_type,
        subject=interaction.subject,
        description=interaction.description,
        outcome=interaction.outcome,
        created_by=user.get("id")
    )
    
    db.add(db_interaction)
    
    # Update customer last activity
    await db.execute(
        Customer.__table__.update()
        .where(Customer.id == interaction.customer_id)
        .values(last_activity_date=date.today())
    )
    
    await db.commit()
    return {"message": "Interaction recorded successfully"}

# Sales Transactions
@app.post("/transactions")
async def create_transaction(
    transaction: SalesTransactionCreate,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Record sales transaction"""
    
    db_transaction = SalesTransaction(
        customer_id=transaction.customer_id,
        product_name=transaction.product_name,
        amount=transaction.amount,
        quantity=transaction.quantity,
        transaction_date=transaction.transaction_date,
        sales_rep_id=user.get("id")
    )
    
    db.add(db_transaction)
    
    # Update customer total revenue
    current_revenue = await db.scalar(
        select(Customer.total_revenue).where(Customer.id == transaction.customer_id)
    )
    new_revenue = (current_revenue or 0) + transaction.amount
    
    await db.execute(
        Customer.__table__.update()
        .where(Customer.id == transaction.customer_id)
        .values(total_revenue=new_revenue, last_activity_date=date.today())
    )
    
    await db.commit()
    return {"message": "Transaction recorded successfully"}

# Churn Risk Analysis
@app.get("/churn-analysis", response_model=List[ChurnRiskResponse])
async def get_churn_analysis(
    risk_level: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get churn risk analysis for customers"""
    
    # Get active customers
    customers_query = select(Customer).where(Customer.status == "active")
    if limit:
        customers_query = customers_query.limit(limit)
    
    customers_result = await db.execute(customers_query)
    customers = customers_result.scalars().all()
    
    churn_results = []
    
    for customer in customers:
        # Calculate churn data
        churn_data = await _calculate_customer_churn_data(customer.id, db)
        churn_analysis = churn_calculator.calculate_churn_risk(churn_data)
        
        # Update customer churn score
        await db.execute(
            Customer.__table__.update()
            .where(Customer.id == customer.id)
            .values(churn_risk_score=churn_analysis["risk_score"])
        )
        
        # Save prediction
        prediction = ChurnPrediction(
            customer_id=customer.id,
            risk_score=churn_analysis["risk_score"],
            risk_level=churn_analysis["risk_level"],
            factors=json.dumps(churn_analysis["factors"])
        )
        db.add(prediction)
        
        # Filter by risk level if specified
        if not risk_level or churn_analysis["risk_level"] == risk_level:
            churn_results.append(ChurnRiskResponse(
                customer_id=customer.id,
                risk_score=churn_analysis["risk_score"],
                risk_level=churn_analysis["risk_level"],
                factors=churn_analysis["factors"],
                recommendations=churn_analysis["recommendations"]
            ))
    
    await db.commit()
    
    # Sort by risk score descending
    churn_results.sort(key=lambda x: x.risk_score, reverse=True)
    
    return churn_results

# Sales Forecasting
@app.get("/sales-forecast")
async def get_sales_forecast(
    months_back: int = Query(12, le=24),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get sales momentum forecast"""
    
    # Get historical sales data
    end_date = date.today()
    start_date = end_date - timedelta(days=months_back * 30)
    
    # Aggregate monthly sales
    monthly_sales = []
    current_date = start_date
    
    while current_date <= end_date:
        month_start = current_date.replace(day=1)
        next_month = (month_start + timedelta(days=32)).replace(day=1)
        
        monthly_revenue = await db.scalar(
            select(func.sum(SalesTransaction.amount))
            .where(and_(
                SalesTransaction.transaction_date >= month_start,
                SalesTransaction.transaction_date < next_month
            ))
        )
        
        monthly_sales.append({
            "month": month_start.strftime("%Y-%m"),
            "revenue": float(monthly_revenue or 0)
        })
        
        current_date = next_month
    
    # Generate forecast
    forecast = forecast_engine.forecast_sales_momentum(monthly_sales)
    
    return {
        "historical_data": monthly_sales,
        "forecast": forecast,
        "generated_at": datetime.now().isoformat()
    }

@app.get("/dashboard")
async def get_crm_dashboard(
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get CRM dashboard metrics"""
    
    # Customer metrics
    total_customers = await db.scalar(select(func.count(Customer.id)))
    active_customers = await db.scalar(
        select(func.count(Customer.id)).where(Customer.status == "active")
    )
    high_risk_customers = await db.scalar(
        select(func.count(Customer.id)).where(Customer.churn_risk_score >= 60)
    )
    
    # Revenue metrics
    total_revenue = await db.scalar(select(func.sum(Customer.total_revenue)))
    monthly_revenue = await db.scalar(
        select(func.sum(SalesTransaction.amount))
        .where(SalesTransaction.transaction_date >= date.today().replace(day=1))
    )
    
    return {
        "customer_metrics": {
            "total_customers": total_customers,
            "active_customers": active_customers,
            "churn_risk_customers": high_risk_customers,
            "retention_rate": ((active_customers / total_customers) * 100) if total_customers > 0 else 0
        },
        "revenue_metrics": {
            "total_revenue": float(total_revenue or 0),
            "monthly_revenue": float(monthly_revenue or 0),
            "avg_customer_value": float((total_revenue / active_customers)) if active_customers > 0 else 0
        },
        "segments": {
            "enterprise": await _get_segment_count("enterprise", db),
            "mid_market": await _get_segment_count("mid-market", db),
            "smb": await _get_segment_count("smb", db)
        }
    }

# Helper functions
async def _calculate_customer_churn_data(customer_id: int, db: AsyncSession) -> Dict:
    """Calculate churn risk data for a customer"""
    
    # Days since last activity
    customer = await db.scalar(select(Customer).where(Customer.id == customer_id))
    days_since_activity = (date.today() - (customer.last_activity_date or customer.acquisition_date)).days
    
    # Interaction frequency (last 3 months)
    three_months_ago = date.today() - timedelta(days=90)
    interaction_count = await db.scalar(
        select(func.count(CustomerInteraction.id))
        .where(and_(
            CustomerInteraction.customer_id == customer_id,
            CustomerInteraction.interaction_date >= three_months_ago
        ))
    )
    
    # Support interaction ratio
    support_interactions = await db.scalar(
        select(func.count(CustomerInteraction.id))
        .where(and_(
            CustomerInteraction.customer_id == customer_id,
            CustomerInteraction.interaction_type == "support",
            CustomerInteraction.interaction_date >= three_months_ago
        ))
    )
    
    support_ratio = (support_interactions / interaction_count) if interaction_count > 0 else 0
    
    # Revenue metrics
    monthly_revenue = customer.total_revenue / 12 if customer.total_revenue > 0 else 0
    
    return {
        "days_since_last_activity": days_since_activity,
        "interactions_per_month": interaction_count / 3,
        "avg_monthly_revenue": monthly_revenue,
        "segment_avg_revenue": 1000,  # Simplified benchmark
        "support_interaction_ratio": support_ratio,
        "engagement_rate": min(interaction_count / 10, 1.0)  # Simplified engagement
    }

async def _get_segment_count(segment: str, db: AsyncSession) -> int:
    """Get customer count by segment"""
    return await db.scalar(
        select(func.count(Customer.id)).where(Customer.segment == segment)
    )

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "crm"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8008)
