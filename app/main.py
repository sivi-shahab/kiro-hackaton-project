from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import (
    live_monitoring, 
    voice_call, 
    auth, 
    bots, 
    conversations, 
    analytics, 
    settings, 
    audit, 
    audio_processing, 
    crm, 
    rag,
    dictionary
)
from app.database import engine
from app.models import (
    audit_log, 
    call_schedule, 
    core, 
    audio_processing as audio_models, 
    crm as crm_models, 
    rag as rag_models,
    dictionary as dict_models
)
from app.services.voice_call_service import CallScheduler
import asyncio

# Create database tables
audit_log.Base.metadata.create_all(bind=engine)
call_schedule.Base.metadata.create_all(bind=engine)
core.Base.metadata.create_all(bind=engine)
audio_models.Base.metadata.create_all(bind=engine)
crm_models.Base.metadata.create_all(bind=engine)
rag_models.Base.metadata.create_all(bind=engine)
dict_models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="TalkBot Live Monitoring API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(live_monitoring.router)
app.include_router(voice_call.router)
app.include_router(auth.router)
app.include_router(bots.router)
app.include_router(conversations.router)
app.include_router(analytics.router)
app.include_router(settings.router)
app.include_router(audit.router)
app.include_router(audio_processing.router)
app.include_router(crm.router)
app.include_router(rag.router)
app.include_router(dictionary.router)

# Initialize call scheduler
scheduler = CallScheduler()

@app.on_event("startup")
async def startup_event():
    # Start call scheduler in background
    asyncio.create_task(scheduler.start_scheduler())

@app.on_event("shutdown")
async def shutdown_event():
    scheduler.stop_scheduler()

@app.get("/")
async def root():
    return {"message": "TalkBot Live Monitoring API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8099)
