from fastapi import FastAPI, Request, HTTPException
import httpx
from typing import Dict, Any
import json

class APIGateway:
    def __init__(self):
        self.services = {
            "auth": "http://auth:8001",
            "ai": "http://ai-core:8002", 
            "analytics": "http://analytics:8003",
            "notifications": "http://notifications:8004",
            "files": "http://files:8005",
            "audit": "http://audit:8006",
            "knowledge": "http://knowledge:8007",
            "crm": "http://crm:8008",
            "audio-audit": "http://audio-audit:8009"
        }
    
    async def route_request(self, service: str, path: str, method: str, 
                          headers: Dict[str, str], body: bytes = None):
        """Route request to appropriate service"""
        if service not in self.services:
            raise HTTPException(status_code=404, detail="Service not found")
            
        service_url = f"{self.services[service]}{path}"
        
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=method,
                url=service_url,
                headers=headers,
                content=body,
                timeout=30.0
            )
            
            return {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "content": response.content
            }

app = FastAPI(title="Hypatix.AI Gateway", version="1.0.0")
gateway = APIGateway()

@app.api_route("/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_request(service: str, path: str, request: Request):
    """Proxy all requests to appropriate services"""
    body = await request.body()
    headers = dict(request.headers)
    
    # Remove host header to avoid conflicts
    headers.pop("host", None)
    
    result = await gateway.route_request(
        service=service,
        path=f"/{path}",
        method=request.method,
        headers=headers,
        body=body
    )
    
    return result

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "gateway"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
