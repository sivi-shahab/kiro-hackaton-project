import asyncio
from datetime import datetime
from typing import Dict, Any
import requests
import json
import base64
from app.models.audio_processing import AudioProcessing
from app.models.dictionary import ProcessingContext
from app.models.audit_log import AuditLog
from app.database import SessionLocal

class GeminiAudioService:
    def __init__(self):
        self.api_key = "your-gemini-api-key"  # Set via environment variable
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
    
    async def transcribe_audio(self, audio_path: str, context: str = None) -> Dict[str, Any]:
        """Transcribe audio using Gemini"""
        
        try:
            # Read audio file
            with open(audio_path, "rb") as f:
                audio_data = base64.b64encode(f.read()).decode()
            
            # Prepare Gemini request
            prompt = "Transcribe this Indonesian audio accurately. "
            if context:
                prompt += f"Context: {context[:1000]}"  # Limit context size
            
            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": "audio/wav",
                                "data": audio_data
                            }
                        }
                    ]
                }],
                "generationConfig": {
                    "temperature": 0.1,
                    "maxOutputTokens": 1000
                }
            }
            
            # Call Gemini API
            headers = {"Content-Type": "application/json"}
            url = f"{self.base_url}/models/gemini-1.5-pro:generateContent?key={self.api_key}"
            
            # Simulate Gemini response (replace with actual API call)
            await asyncio.sleep(2)  # Simulate API delay
            
            # Simulated response based on context
            if context and "banking" in context.lower():
                transcription = "Selamat pagi, saya ingin membuka rekening tabungan baru. Berapa setoran awal minimum yang diperlukan?"
            elif context and "customer_service" in context.lower():
                transcription = "Terima kasih telah menghubungi layanan pelanggan kami. Ada yang bisa saya bantu hari ini?"
            else:
                transcription = "Halo, saya memerlukan bantuan untuk menyelesaikan masalah dengan akun saya."
            
            return {
                "success": True,
                "transcription": transcription,
                "confidence": 0.92,
                "language": "id-ID",
                "processing_time": 2.1,
                "model": "gemini-1.5-pro"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "transcription": "",
                "confidence": 0.0
            }
    
    async def enhance_transcription(self, original_text: str, context: str = None) -> Dict[str, Any]:
        """Enhance transcription using Gemini with context"""
        
        try:
            prompt = f"""
Improve this Indonesian transcription for accuracy and clarity:

Original: "{original_text}"

Instructions:
1. Fix any speech recognition errors
2. Correct grammar and punctuation
3. Ensure proper Indonesian spelling
4. Maintain the original meaning
5. Use formal/professional language appropriate for customer service

{f"Domain Context: {context[:500]}" if context else ""}

Return only the improved transcription.
"""
            
            payload = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "temperature": 0.2,
                    "maxOutputTokens": 500
                }
            }
            
            # Simulate Gemini enhancement
            await asyncio.sleep(1)
            
            # Apply context-aware improvements
            enhanced_text = original_text
            corrections = []
            
            # Banking context corrections
            if context and "banking" in context.lower():
                replacements = {
                    "rekeking": "rekening",
                    "tabugan": "tabungan", 
                    "transper": "transfer",
                    "kredet": "kredit"
                }
                for wrong, correct in replacements.items():
                    if wrong in enhanced_text.lower():
                        enhanced_text = enhanced_text.replace(wrong, correct)
                        corrections.append(f"{wrong} → {correct}")
            
            # General improvements
            enhanced_text = enhanced_text.replace("terimakasih", "terima kasih")
            enhanced_text = enhanced_text.replace("mohon maaf", "mohon maaf")
            
            # Add proper punctuation
            if not enhanced_text.endswith(('.', '?', '!')):
                enhanced_text += "."
            
            return {
                "success": True,
                "enhanced_text": enhanced_text,
                "original_text": original_text,
                "corrections": corrections,
                "confidence_improvement": 0.15,
                "model": "gemini-1.5-pro"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "enhanced_text": original_text,
                "corrections": []
            }

class VoiceCallService:
    def __init__(self):
        self.call_provider = "twilio"
        self.gemini_service = GeminiAudioService()
    
    async def make_call(self, call_schedule) -> Dict[str, Any]:
        """Execute voice call with Gemini-enhanced processing"""
        
        print(f"🔊 Initiating call to {call_schedule.phone_number}")
        print(f"📞 Customer: {call_schedule.customer_name}")
        
        # Simulate call process with Gemini integration
        await self._simulate_call_process_with_gemini(call_schedule)
        
        # Log the call attempt
        await self._log_call_attempt(call_schedule)
        
        # Simulate success/failure
        import random
        success = random.random() > 0.1
        
        result = {
            "success": success,
            "call_duration": random.randint(30, 180) if success else 0,
            "status": "completed" if success else "no_answer",
            "timestamp": datetime.now().isoformat(),
            "provider_call_id": f"call_{call_schedule.id}_{int(datetime.now().timestamp())}",
            "gemini_enhanced": True
        }
        
        print(f"✅ Call result: {result['status']}")
        return result
    
    async def _simulate_call_process_with_gemini(self, call_schedule):
        """Simulate call with Gemini transcription"""
        
        # Get relevant context from dictionary
        db = SessionLocal()
        try:
            # Get latest banking context
            context_record = db.query(ProcessingContext).filter(
                ProcessingContext.context_name.ilike("%banking%")
            ).order_by(ProcessingContext.created_at.desc()).first()
            
            context = context_record.context_data if context_record else None
            
        except Exception as e:
            context = None
        finally:
            db.close()
        
        statuses = [
            ("dialing", 2),
            ("ringing", 3),
            ("connected", 1),
            ("transcribing", 3),  # Gemini transcription
            ("enhancing", 2),     # Gemini enhancement
            ("completed", 1)
        ]
        
        for status, duration in statuses:
            print(f"📱 Call status: {status}")
            
            if status == "transcribing":
                print("🧠 Using Gemini for real-time transcription...")
                # Simulate audio file path
                audio_path = f"temp_audio_{call_schedule.id}.wav"
                
                # Gemini transcription
                transcription_result = await self.gemini_service.transcribe_audio(
                    audio_path, context
                )
                
                if transcription_result["success"]:
                    print(f"📝 Transcribed: {transcription_result['transcription'][:100]}...")
                    print(f"🎯 Confidence: {transcription_result['confidence']:.2f}")
            
            elif status == "enhancing":
                print("✨ Enhancing transcription with Gemini...")
                # Simulate enhancement
                if 'transcription_result' in locals():
                    enhancement_result = await self.gemini_service.enhance_transcription(
                        transcription_result["transcription"], context
                    )
                    
                    if enhancement_result["success"]:
                        print(f"🔧 Enhanced: {enhancement_result['enhanced_text'][:100]}...")
                        if enhancement_result["corrections"]:
                            print(f"🔄 Corrections: {', '.join(enhancement_result['corrections'])}")
            
            await asyncio.sleep(duration)
    
    async def _log_call_attempt(self, call_schedule):
        """Log call attempt with Gemini usage"""
        db = SessionLocal()
        try:
            audit_entry = AuditLog(
                action="Gemini Voice Call",
                details=f"AI-enhanced call to {call_schedule.phone_number} ({call_schedule.call_type})",
                meta_data={
                    "phone_number": call_schedule.phone_number,
                    "customer_name": call_schedule.customer_name,
                    "call_type": call_schedule.call_type,
                    "scheduled_time": call_schedule.scheduled_time.isoformat(),
                    "retry_count": call_schedule.retry_count,
                    "gemini_enabled": True,
                    "ai_features": ["transcription", "enhancement", "context_aware"]
                }
            )
            db.add(audit_entry)
            db.commit()
        except Exception as e:
            print(f"Failed to log call attempt: {e}")
        finally:
            db.close()

class CallScheduler:
    """Background service with Gemini integration"""
    
    def __init__(self):
        self.voice_service = VoiceCallService()
        self.running = False
    
    async def start_scheduler(self):
        """Start scheduler with Gemini capabilities"""
        self.running = True
        print("🕐 Gemini-enhanced call scheduler started")
        
        while self.running:
            await self._check_and_execute_calls()
            await asyncio.sleep(60)
    
    def stop_scheduler(self):
        """Stop the scheduler"""
        self.running = False
        print("⏹️ Gemini call scheduler stopped")
    
    async def _check_and_execute_calls(self):
        """Execute calls with Gemini processing"""
        db = SessionLocal()
        try:
            from app.models.call_schedule import CallSchedule
            current_time = datetime.now()
            
            pending_calls = db.query(CallSchedule).filter(
                CallSchedule.scheduled_time <= current_time,
                CallSchedule.status == "scheduled"
            ).all()
            
            for call in pending_calls:
                print(f"⏰ Executing Gemini-enhanced call: {call.id}")
                
                call.status = "calling"
                db.commit()
                
                # Execute with Gemini
                result = await self.voice_service.make_call(call)
                
                # Update status
                if result["success"]:
                    call.status = "completed"
                    call.completed_at = datetime.now()
                else:
                    call.retry_count += 1
                    if call.retry_count >= call.max_retries:
                        call.status = "failed"
                    else:
                        call.status = "scheduled"
                        from datetime import timedelta
                        call.scheduled_time = datetime.now() + timedelta(hours=1)
                
                db.commit()
                
        except Exception as e:
            print(f"Error in Gemini scheduler: {e}")
        finally:
            db.close()
