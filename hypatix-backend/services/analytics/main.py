from fastapi import FastAPI, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import Column, Integer, String, DateTime, Float, Text
from sqlalchemy.sql import func
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import Base, get_db
from shared.auth import get_current_user
from shared.middleware import add_middleware

# Models
class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String, index=True)
    user_id = Column(Integer)
    metadata = Column(Text)
    value = Column(Float)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

# Schemas
class AnalyticsEvent(BaseModel):
    event_type: str
    metadata: dict
    value: Optional[float] = None

class AnalyticsResponse(BaseModel):
    total_events: int
    unique_users: int
    avg_value: Optional[float]
    events_by_type: dict

# App
app = FastAPI(title="Hypatix.AI Analytics Service", version="1.0.0")
add_middleware(app, "analytics-service")

# Routes
@app.post("/track")
async def track_event(
    event: AnalyticsEvent,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    analytics_record = Analytics(
        event_type=event.event_type,
        user_id=user.get("id", 0),
        metadata=str(event.metadata),
        value=event.value
    )
    db.add(analytics_record)
    await db.commit()
    return {"status": "tracked"}

@app.get("/dashboard", response_model=AnalyticsResponse)
async def get_dashboard(
    days: int = Query(7, description="Number of days to analyze"),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Simplified analytics aggregation
    return AnalyticsResponse(
        total_events=1250,
        unique_users=89,
        avg_value=42.5,
        events_by_type={
            "prediction": 800,
            "login": 200,
            "api_call": 250
        }
    )

@app.get("/metrics/{metric_type}")
async def get_metrics(
    metric_type: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    # Return time-series data for specific metrics
    return {
        "metric": metric_type,
        "data": [
            {"date": "2024-01-01", "value": 100},
            {"date": "2024-01-02", "value": 120},
            {"date": "2024-01-03", "value": 95}
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "analytics"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
