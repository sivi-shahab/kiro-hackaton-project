from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
import asyncio
import json
from datetime import datetime
from app.database import get_db
from app.models.audit_log import AuditLog

router = APIRouter(prefix="/live-monitoring", tags=["Live Monitoring"])

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except:
                pass

manager = ConnectionManager()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send initial status
        await websocket.send_text(json.dumps({
            "type": "status",
            "status": "Dialing",
            "timestamp": datetime.now().isoformat()
        }))
        
        # Simulate connection after 3 seconds
        await asyncio.sleep(3)
        await websocket.send_text(json.dumps({
            "type": "status", 
            "status": "Connected",
            "timestamp": datetime.now().isoformat()
        }))
        
        # Start conversation simulation
        await simulate_conversation(websocket)
        
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def simulate_conversation(websocket: WebSocket):
    conversation_data = [
        {"speaker": "Agent", "text": "Hello, thank you for calling our support center."},
        {"speaker": "Customer", "text": "Hi, I need help with my account balance."},
        {"speaker": "Agent", "text": "I'd be happy to help you with that."},
        {"speaker": "Agent", "text": "Can you please provide your account number?"},
        {"speaker": "Customer", "text": "Sure, it's 123456789."},
        {"speaker": "Agent", "text": "Thank you. Let me check your account details."},
        {"speaker": "Agent", "text": "I can see your current balance is $1,250."},
        {"speaker": "Customer", "text": "That seems correct. Thank you for your help."},
        {"speaker": "Agent", "text": "You're welcome! Is there anything else I can help you with?"},
        {"speaker": "Customer", "text": "No, that's all. Have a great day!"}
    ]
    
    full_transcript = []
    
    for line in conversation_data:
        message = {
            "type": "transcript",
            "speaker": line["speaker"],
            "text": line["text"],
            "timestamp": datetime.now().isoformat()
        }
        
        await websocket.send_text(json.dumps(message))
        full_transcript.append(line)
        await asyncio.sleep(2)
    
    # Log to audit after conversation ends
    await log_conversation_to_audit(full_transcript)
    
    # Send conversation end status
    await websocket.send_text(json.dumps({
        "type": "status",
        "status": "Disconnected", 
        "timestamp": datetime.now().isoformat()
    }))

async def log_conversation_to_audit(transcript: List[dict]):
    db = next(get_db())
    try:
        audit_entry = AuditLog(
            action="TalkBot Conversation",
            details=f"Live monitoring session completed with {len(transcript)} exchanges",
            meta_data={"transcript": transcript, "module": "TalkBot"},
            timestamp=datetime.now()
        )
        db.add(audit_entry)
        db.commit()
    except Exception as e:
        print(f"Failed to log conversation: {e}")
    finally:
        db.close()

@router.get("/status")
async def get_monitoring_status():
    return {
        "active_connections": len(manager.active_connections),
        "status": "operational"
    }
