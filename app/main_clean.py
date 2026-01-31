from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.presentation.api import (
    AuthController, CustomerController, VoiceCallController,
    AudioProcessingController, DictionaryController, 
    RAGController, CRMController, talkbot_exception_handler
)
from app.shared.exceptions import TalkBotError
from app.infrastructure.database.models import Base
from app.infrastructure.dependencies import engine

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="TalkBot Clean Architecture API",
    description="AI-Powered Customer Service Automation with Clean Architecture",
    version="2.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception Handler
app.add_exception_handler(TalkBotError, talkbot_exception_handler)

# Initialize Controllers
auth_controller = AuthController()
customer_controller = CustomerController()
voice_call_controller = VoiceCallController()
audio_processing_controller = AudioProcessingController()
dictionary_controller = DictionaryController()
rag_controller = RAGController()
crm_controller = CRMController()

# Include Routers
app.include_router(auth_controller.router)
app.include_router(customer_controller.router)
app.include_router(voice_call_controller.router)
app.include_router(audio_processing_controller.router)
app.include_router(dictionary_controller.router)
app.include_router(rag_controller.router)
app.include_router(crm_controller.router)

@app.get("/")
async def root():
    return {
        "message": "TalkBot Clean Architecture API",
        "version": "2.0.0",
        "architecture": "Clean Architecture",
        "features": [
            "Authentication & Authorization",
            "Customer Management",
            "Voice Call Automation",
            "AI Audio Processing",
            "Dictionary Management",
            "Real-time Monitoring"
        ]
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "architecture": "clean",
        "layers": {
            "presentation": "FastAPI Controllers",
            "core": "Use Cases & Entities",
            "infrastructure": "Repositories & External Services"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
