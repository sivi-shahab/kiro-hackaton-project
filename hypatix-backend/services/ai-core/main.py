from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.sql import func
from pydantic import BaseModel
from typing import List, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import Base, get_db
from shared.auth import get_current_user
from shared.middleware import add_middleware
from shared.config import settings

# Models
class AIModel(Base):
    __tablename__ = "ai_models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    version = Column(String)
    model_type = Column(String)  # classification, regression, nlp, etc.
    status = Column(String, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer)
    input_data = Column(Text)
    output_data = Column(Text)
    confidence = Column(Float)
    user_id = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# Schemas
class PredictionRequest(BaseModel):
    model_name: str
    input_data: dict

class PredictionResponse(BaseModel):
    prediction: dict
    confidence: float
    model_used: str

class ModelInfo(BaseModel):
    id: int
    name: str
    version: str
    model_type: str
    status: str

# App
app = FastAPI(title="Hypatix.AI Core Service", version="1.0.0")
add_middleware(app, "ai-core-service")

# ML Processing (simplified)
class AIProcessor:
    def __init__(self):
        self.models = {
            "sentiment": self._sentiment_analysis,
            "classification": self._classification,
            "regression": self._regression
        }
    
    def _sentiment_analysis(self, text: str):
        # Simplified sentiment analysis
        positive_words = ["good", "great", "excellent", "amazing", "wonderful"]
        negative_words = ["bad", "terrible", "awful", "horrible", "worst"]
        
        text_lower = text.lower()
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        
        if pos_count > neg_count:
            return {"sentiment": "positive", "score": 0.8}
        elif neg_count > pos_count:
            return {"sentiment": "negative", "score": 0.8}
        else:
            return {"sentiment": "neutral", "score": 0.5}
    
    def _classification(self, data: dict):
        # Simplified classification
        return {"class": "category_a", "probability": 0.85}
    
    def _regression(self, data: dict):
        # Simplified regression
        return {"value": 42.5, "confidence": 0.92}
    
    def predict(self, model_name: str, input_data: dict):
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not found")
        
        if model_name == "sentiment" and "text" in input_data:
            return self.models[model_name](input_data["text"])
        else:
            return self.models[model_name](input_data)

processor = AIProcessor()

# Routes
@app.post("/predict", response_model=PredictionResponse)
async def make_prediction(
    request: PredictionRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        result = processor.predict(request.model_name, request.input_data)
        
        # Save prediction to database
        prediction = Prediction(
            model_id=1,  # Simplified
            input_data=str(request.input_data),
            output_data=str(result),
            confidence=result.get("score", result.get("confidence", 0.0)),
            user_id=user.get("id", 0)
        )
        db.add(prediction)
        await db.commit()
        
        return PredictionResponse(
            prediction=result,
            confidence=result.get("score", result.get("confidence", 0.0)),
            model_used=request.model_name
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/predict-with-context", response_model=PredictionResponse)
async def predict_with_knowledge_context(
    request: PredictionRequest,
    context_query: str = None,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Make prediction with knowledge base context"""
    try:
        # Get knowledge context if query provided
        context = ""
        if context_query:
            # Search knowledge base
            async with httpx.AsyncClient() as client:
                kb_response = await client.post(
                    f"{settings.knowledge_service_url}/search",
                    json={"query": context_query, "limit": 3},
                    headers={"Authorization": f"Bearer {user.get('token', '')}"}
                )
                if kb_response.status_code == 200:
                    kb_results = kb_response.json()
                    context = "\n".join([r["chunk_text"] for r in kb_results[:2]])
        
        # Enhanced input with context
        enhanced_input = request.input_data.copy()
        if context and request.model_name == "sentiment":
            enhanced_input["context"] = context
        
        result = processor.predict(request.model_name, enhanced_input)
        
        # Save prediction
        prediction = Prediction(
            model_id=1,
            input_data=str(enhanced_input),
            output_data=str(result),
            confidence=result.get("score", result.get("confidence", 0.0)),
            user_id=user.get("id", 0)
        )
        db.add(prediction)
        await db.commit()
        
        return PredictionResponse(
            prediction=result,
            confidence=result.get("score", result.get("confidence", 0.0)),
            model_used=request.model_name
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/models", response_model=List[ModelInfo])
async def list_models(db: AsyncSession = Depends(get_db)):
    # Return available models
    return [
        ModelInfo(id=1, name="sentiment", version="1.0", model_type="nlp", status="active"),
        ModelInfo(id=2, name="classification", version="1.0", model_type="classification", status="active"),
        ModelInfo(id=3, name="regression", version="1.0", model_type="regression", status="active")
    ]

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ai-core"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
