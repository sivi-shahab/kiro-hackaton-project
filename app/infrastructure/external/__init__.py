import os
import asyncio
import base64
import hashlib
import jwt
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from app.core.entities import User
from app.core.interfaces import IGeminiService, IVoiceCallService, IFileStorageService, IAuthService
from app.shared.exceptions import GeminiServiceError, VoiceCallError, FileStorageError, InvalidCredentialsError

class GeminiService(IGeminiService):
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "your-gemini-api-key")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
    
    async def transcribe_audio(self, audio_path: str, context: Optional[str] = None) -> Dict[str, Any]:
        try:
            # Simulate Gemini transcription
            await asyncio.sleep(2)
            
            # Context-aware transcription simulation
            if context and "banking" in context.lower():
                transcriptions = [
                    "Selamat pagi, saya ingin membuka rekening tabungan baru di bank ini.",
                    "Berapa biaya administrasi bulanan untuk rekening tabungan reguler?",
                    "Saya perlu bantuan untuk transfer uang ke rekening lain."
                ]
            else:
                transcriptions = [
                    "Halo, saya memerlukan informasi tentang produk Anda.",
                    "Mohon maaf, bisakah Anda mengulangi penjelasan tadi?",
                    "Terima kasih atas bantuan dan penjelasannya."
                ]
            
            import random
            transcription = random.choice(transcriptions)
            
            return {
                "success": True,
                "transcription": transcription,
                "confidence": 0.94,
                "language": "id-ID",
                "model": "gemini-1.5-pro",
                "context_used": bool(context)
            }
            
        except Exception as e:
            raise GeminiServiceError(f"Transcription failed: {str(e)}")
    
    async def enhance_transcription(self, text: str, context: Optional[str] = None) -> Dict[str, Any]:
        try:
            await asyncio.sleep(1)
            
            enhanced_text = text
            corrections = []
            
            # Apply context-aware corrections
            if context and "banking" in context.lower():
                banking_corrections = {
                    "rekeking": "rekening",
                    "tabugan": "tabungan",
                    "transper": "transfer"
                }
                for wrong, correct in banking_corrections.items():
                    if wrong in enhanced_text.lower():
                        enhanced_text = enhanced_text.replace(wrong, correct)
                        corrections.append(f"{wrong} → {correct}")
            
            # General improvements
            enhanced_text = enhanced_text.strip()
            if not enhanced_text.endswith(('.', '?', '!')):
                enhanced_text += "."
            
            return {
                "success": True,
                "enhanced_text": enhanced_text,
                "original_text": text,
                "corrections": corrections,
                "confidence_improvement": 0.12,
                "model": "gemini-1.5-pro"
            }
            
        except Exception as e:
            raise GeminiServiceError(f"Enhancement failed: {str(e)}")
    
    async def check_compliance(self, text: str, context: Optional[str] = None) -> Dict[str, Any]:
        try:
            await asyncio.sleep(1.5)
            
            issues = []
            score = 100.0
            
            # Enhanced compliance rules
            high_risk_patterns = ["return tinggi", "profit pasti", "untung besar"]
            regulatory_patterns = ["kredit", "pinjaman", "investasi"]
            prohibited_patterns = ["money laundering", "pencucian uang"]
            
            text_lower = text.lower()
            
            for pattern in high_risk_patterns:
                if pattern in text_lower:
                    issues.append({
                        "type": "high_risk",
                        "pattern": pattern,
                        "severity": "high"
                    })
                    score -= 25
            
            for pattern in regulatory_patterns:
                if pattern in text_lower:
                    issues.append({
                        "type": "regulatory",
                        "pattern": pattern,
                        "severity": "medium"
                    })
                    score -= 5
            
            for pattern in prohibited_patterns:
                if pattern in text_lower:
                    issues.append({
                        "type": "prohibited",
                        "pattern": pattern,
                        "severity": "critical"
                    })
                    score -= 50
            
            risk_level = "low"
            if score < 50:
                risk_level = "critical"
            elif score < 70:
                risk_level = "high"
            elif score < 85:
                risk_level = "medium"
            
            return {
                "success": True,
                "compliance_score": max(0, score),
                "risk_level": risk_level,
                "issues": issues,
                "total_issues": len(issues)
            }
            
        except Exception as e:
            raise GeminiServiceError(f"Compliance check failed: {str(e)}")

class VoiceCallService(IVoiceCallService):
    def __init__(self):
        self.provider = "twilio"
    
    async def make_call(self, call_schedule) -> Dict[str, Any]:
        try:
            # Simulate call process
            await asyncio.sleep(3)
            
            import random
            success = random.random() > 0.1
            
            return {
                "success": success,
                "call_duration": random.randint(30, 180) if success else 0,
                "status": "completed" if success else "no_answer",
                "timestamp": datetime.now().isoformat(),
                "provider_call_id": f"call_{call_schedule.id}_{int(datetime.now().timestamp())}"
            }
            
        except Exception as e:
            raise VoiceCallError(f"Call failed: {str(e)}")
    
    async def get_call_status(self, call_id: str) -> Dict[str, Any]:
        return {
            "call_id": call_id,
            "status": "completed",
            "duration": 120
        }

class FileStorageService(IFileStorageService):
    def __init__(self):
        self.storage_path = "uploads"
        os.makedirs(self.storage_path, exist_ok=True)
    
    async def save_file(self, file_content: bytes, filename: str) -> str:
        try:
            file_path = os.path.join(self.storage_path, filename)
            with open(file_path, "wb") as f:
                f.write(file_content)
            return file_path
        except Exception as e:
            raise FileStorageError(f"Failed to save file: {str(e)}")
    
    async def get_file(self, file_path: str) -> bytes:
        try:
            with open(file_path, "rb") as f:
                return f.read()
        except Exception as e:
            raise FileStorageError(f"Failed to read file: {str(e)}")
    
    async def delete_file(self, file_path: str) -> bool:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            raise FileStorageError(f"Failed to delete file: {str(e)}")

class AuthService(IAuthService):
    def __init__(self):
        self.secret_key = os.getenv("JWT_SECRET_KEY", "your-secret-key")
        self.algorithm = "HS256"
        self.access_token_expire_hours = 24
    
    async def authenticate_user(self, username: str, password: str) -> Optional[User]:
        # This would typically query the database through a repository
        # For now, we'll return None to indicate authentication should be handled in use case
        return None
    
    async def create_access_token(self, user: User) -> str:
        try:
            to_encode = {"sub": user.id, "username": user.username, "role": user.role}
            expire = datetime.utcnow() + timedelta(hours=self.access_token_expire_hours)
            to_encode.update({"exp": expire})
            return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        except Exception as e:
            raise InvalidCredentialsError(f"Token creation failed: {str(e)}")
    
    async def verify_token(self, token: str) -> Optional[User]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id: int = payload.get("sub")
            username: str = payload.get("username")
            role: str = payload.get("role")
            
            if user_id is None:
                return None
            
            # Create user object from token data
            # In real implementation, you'd fetch from database
            user = User(
                username=username,
                email="",  # Would be fetched from DB
                password_hash="",  # Not needed for token verification
                role=role,
                id=user_id
            )
            return user
            
        except jwt.PyJWTError:
            return None
    
    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str, hashed: str) -> bool:
        return self.hash_password(password) == hashed
