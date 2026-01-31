from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
import time
import httpx
import json
from .config import settings
from .database import AsyncSessionLocal
from .audit import AuditLog

async def log_audit_trail(request: Request, response_status: int, user_data: dict = None):
    """Log request to audit trail"""
    try:
        async with AsyncSessionLocal() as db:
            # Get request body safely
            body = None
            if hasattr(request.state, "body"):
                body = request.state.body.decode() if request.state.body else None
            
            audit_log = AuditLog(
                user_id=user_data.get("id") if user_data else None,
                user_email=user_data.get("email") if user_data else None,
                action=f"{request.method} {request.url.path}",
                ip_address=request.client.host if request.client else "unknown",
                user_agent=request.headers.get("user-agent"),
                request_body=body,
                response_status=response_status
            )
            
            db.add(audit_log)
            await db.commit()
    except Exception as e:
        # Don't fail the request if audit logging fails
        print(f"Audit logging failed: {e}")

def add_middleware(app: FastAPI, service_name: str = "unknown"):
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Trusted hosts
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"]
    )
    
    # Audit Trail + Request timing
    @app.middleware("http")
    async def audit_and_timing_middleware(request: Request, call_next):
        start_time = time.time()
        request.state.service_name = service_name
        
        # Store request body for audit
        if request.method in ["POST", "PUT", "PATCH"]:
            body = await request.body()
            request.state.body = body
            
            # Recreate request with body for next middleware
            async def receive():
                return {"type": "http.request", "body": body}
            request._receive = receive
        
        # Get user data from auth header if present
        user_data = None
        auth_header = request.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            try:
                # Extract user from token (simplified)
                token = auth_header.split(" ")[1]
                # In real implementation, decode JWT here
                user_data = {"id": 1, "email": "user@example.com"}
            except:
                pass
        
        response = await call_next(request)
        
        # Log to audit trail
        await log_audit_trail(request, response.status_code, user_data)
        
        # Add timing headers
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        response.headers["X-Service-Name"] = service_name
        
        return response
