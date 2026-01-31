import base64
import io
import json
import re
import uuid
from datetime import datetime
from typing import Dict, List, Tuple
import librosa
import soundfile as sf
from pydub import AudioSegment
import numpy as np

class AudioProcessor:
    """Audio preprocessing and analysis"""
    
    def preprocess_audio(self, audio_data: bytes) -> Dict:
        """Preprocess audio for transcription"""
        try:
            # Load audio from bytes
            audio_io = io.BytesIO(audio_data)
            audio_segment = AudioSegment.from_file(audio_io)
            
            # Convert to standard format (16kHz, mono, WAV)
            audio_segment = audio_segment.set_frame_rate(16000).set_channels(1)
            
            # Normalize audio
            audio_segment = audio_segment.normalize()
            
            # Export to bytes
            output_io = io.BytesIO()
            audio_segment.export(output_io, format="wav")
            processed_audio = output_io.getvalue()
            
            # Get audio metadata
            duration = len(audio_segment) / 1000.0  # seconds
            sample_rate = audio_segment.frame_rate
            
            return {
                "processed_audio": base64.b64encode(processed_audio).decode(),
                "duration": duration,
                "sample_rate": sample_rate,
                "channels": audio_segment.channels,
                "format": "wav"
            }
        except Exception as e:
            raise Exception(f"Audio preprocessing failed: {str(e)}")

class TranscriptionEngine:
    """Simulated speech-to-text transcription"""
    
    def transcribe_audio(self, audio_data: bytes) -> Dict:
        """Simulate audio transcription"""
        # Simulate processing time and transcription
        # In production, integrate with services like Whisper, Google Speech-to-Text, etc.
        
        simulated_transcripts = [
            "Selamat pagi, saya ingin mengajukan kredit dengan nama John Doe, nomor KTP 1234567890123456, nomor rekening 9876543210.",
            "Halo, saya butuh bantuan untuk transfer ke rekening atas nama Jane Smith dengan nomor 1122334455, email jane@email.com.",
            "Permisi, saya mau komplain tentang layanan. Nama saya Ahmad dengan nomor telepon 081234567890.",
            "Saya ingin membuka tabungan baru. Data saya: nama Siti Nurhaliza, KTP 9876543210987654, alamat Jl. Sudirman No. 123."
        ]
        
        # Simulate transcription result
        transcript = np.random.choice(simulated_transcripts)
        confidence = np.random.uniform(0.85, 0.98)
        
        return {
            "transcript": transcript,
            "confidence": confidence,
            "language": "id-ID",
            "segments": [
                {
                    "start": 0.0,
                    "end": 10.5,
                    "text": transcript,
                    "confidence": confidence
                }
            ]
        }

class ComplianceChecker:
    """BI/OJK compliance checking"""
    
    def __init__(self):
        self.bi_regulations = [
            "PBI No. 18/40/PBI/2016",  # Customer Due Diligence
            "PBI No. 19/12/PBI/2017",  # Financial Technology
            "SEOJK No. 18/SEOJK.02/2017"  # Digital Financial Innovation
        ]
        
        self.compliance_keywords = {
            "high_risk": ["kredit macet", "blacklist", "pinjaman bermasalah", "gagal bayar"],
            "medium_risk": ["kredit", "pinjaman", "bunga", "agunan", "jaminan"],
            "sensitive_data": ["ktp", "nomor rekening", "pin", "password", "otp"]
        }
    
    def check_compliance(self, transcript: str) -> Dict:
        """Check BI/OJK compliance violations"""
        
        violations = []
        risk_score = 0.0
        
        text_lower = transcript.lower()
        
        # Check for high-risk keywords
        for keyword in self.compliance_keywords["high_risk"]:
            if keyword in text_lower:
                violations.append({
                    "type": "high_risk_content",
                    "keyword": keyword,
                    "regulation": "PBI No. 18/40/PBI/2016",
                    "severity": "high"
                })
                risk_score += 30
        
        # Check for medium-risk keywords
        for keyword in self.compliance_keywords["medium_risk"]:
            if keyword in text_lower:
                violations.append({
                    "type": "financial_discussion",
                    "keyword": keyword,
                    "regulation": "PBI No. 19/12/PBI/2017",
                    "severity": "medium"
                })
                risk_score += 10
        
        # Check for sensitive data exposure
        for keyword in self.compliance_keywords["sensitive_data"]:
            if keyword in text_lower:
                violations.append({
                    "type": "sensitive_data_exposure",
                    "keyword": keyword,
                    "regulation": "SEOJK No. 18/SEOJK.02/2017",
                    "severity": "high"
                })
                risk_score += 25
        
        # Determine risk level
        if risk_score >= 70:
            risk_level = "critical"
        elif risk_score >= 50:
            risk_level = "high"
        elif risk_score >= 20:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        recommendations = self._generate_compliance_recommendations(violations)
        
        return {
            "risk_score": min(risk_score, 100),
            "risk_level": risk_level,
            "violations": violations,
            "recommendations": recommendations,
            "applicable_regulations": self.bi_regulations
        }
    
    def _generate_compliance_recommendations(self, violations: List[Dict]) -> List[str]:
        """Generate compliance recommendations"""
        recommendations = []
        
        if any(v["severity"] == "high" for v in violations):
            recommendations.append("Immediate review required by compliance officer")
            recommendations.append("Consider additional customer verification")
        
        if any(v["type"] == "sensitive_data_exposure" for v in violations):
            recommendations.append("Implement additional PII protection measures")
            recommendations.append("Review data handling procedures")
        
        if any(v["type"] == "high_risk_content" for v in violations):
            recommendations.append("Escalate to risk management team")
            recommendations.append("Enhanced due diligence required")
        
        return recommendations

class PIIRedactor:
    """PII detection and redaction"""
    
    def __init__(self):
        self.pii_patterns = {
            "ktp": r"\b\d{16}\b",  # Indonesian ID number
            "phone": r"\b(?:\+62|0)\d{9,12}\b",  # Indonesian phone
            "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
            "account": r"\b\d{10,16}\b",  # Bank account number
            "name": r"\b[A-Z][a-z]+ [A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b"  # Proper names
        }
    
    def detect_and_redact_pii(self, text: str) -> Dict:
        """Detect and redact PII from text"""
        
        detections = []
        redacted_text = text
        
        for pii_type, pattern in self.pii_patterns.items():
            matches = re.finditer(pattern, text)
            
            for match in matches:
                original = match.group()
                start, end = match.span()
                
                # Generate redacted version
                if pii_type == "ktp":
                    redacted = f"****{original[-4:]}"
                elif pii_type == "phone":
                    redacted = f"****{original[-4:]}"
                elif pii_type == "email":
                    parts = original.split("@")
                    redacted = f"****@{parts[1]}"
                elif pii_type == "account":
                    redacted = f"****{original[-4:]}"
                else:  # name
                    redacted = "[REDACTED_NAME]"
                
                detections.append({
                    "pii_type": pii_type,
                    "original_text": original,
                    "redacted_text": redacted,
                    "confidence_score": 0.95,  # Simulated confidence
                    "position_start": start,
                    "position_end": end
                })
                
                # Replace in text
                redacted_text = redacted_text.replace(original, redacted, 1)
        
        return {
            "original_text": text,
            "redacted_text": redacted_text,
            "detections": detections,
            "pii_count": len(detections)
        }

class AudioSynthesizer:
    """Audio synthesis and final processing"""
    
    def synthesize_results(self, audit_data: Dict) -> Dict:
        """Synthesize final audit results"""
        
        # Compile all processing results
        synthesis = {
            "audit_summary": {
                "total_duration": audit_data.get("duration", 0),
                "processing_time": audit_data.get("processing_time", 0),
                "status": "completed"
            },
            "transcription_quality": {
                "confidence": audit_data.get("transcription", {}).get("confidence", 0),
                "language_detected": audit_data.get("transcription", {}).get("language", "unknown")
            },
            "compliance_assessment": {
                "risk_level": audit_data.get("compliance", {}).get("risk_level", "unknown"),
                "violations_count": len(audit_data.get("compliance", {}).get("violations", [])),
                "requires_review": audit_data.get("compliance", {}).get("risk_level") in ["high", "critical"]
            },
            "privacy_protection": {
                "pii_detected": audit_data.get("pii", {}).get("pii_count", 0),
                "redaction_applied": audit_data.get("pii", {}).get("pii_count", 0) > 0,
                "data_classification": "confidential" if audit_data.get("pii", {}).get("pii_count", 0) > 0 else "internal"
            },
            "recommendations": self._generate_final_recommendations(audit_data),
            "next_actions": self._determine_next_actions(audit_data)
        }
        
        return synthesis
    
    def _generate_final_recommendations(self, audit_data: Dict) -> List[str]:
        """Generate final recommendations"""
        recommendations = []
        
        compliance = audit_data.get("compliance", {})
        pii = audit_data.get("pii", {})
        
        if compliance.get("risk_level") in ["high", "critical"]:
            recommendations.append("Immediate compliance review required")
        
        if pii.get("pii_count", 0) > 0:
            recommendations.append("Implement enhanced data protection measures")
        
        if compliance.get("risk_score", 0) > 50:
            recommendations.append("Consider additional customer verification")
        
        recommendations.append("Archive processed audio with appropriate retention policy")
        
        return recommendations
    
    def _determine_next_actions(self, audit_data: Dict) -> List[str]:
        """Determine required next actions"""
        actions = []
        
        compliance = audit_data.get("compliance", {})
        
        if compliance.get("risk_level") == "critical":
            actions.append("Escalate to compliance officer within 24 hours")
            actions.append("Suspend related transactions pending review")
        elif compliance.get("risk_level") == "high":
            actions.append("Schedule compliance review within 48 hours")
            actions.append("Flag customer account for enhanced monitoring")
        
        if audit_data.get("pii", {}).get("pii_count", 0) > 3:
            actions.append("Review data handling procedures")
        
        actions.append("Generate compliance report")
        actions.append("Update customer risk profile")
        
        return actions
