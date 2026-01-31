import re
import json
import asyncio
from typing import Dict, Any, Optional
from pydantic import BaseModel
from enum import Enum
import google.generativeai as genai
import os

class SentimentType(str, Enum):
    POSITIVE = "POSITIVE"
    NEUTRAL = "NEUTRAL"
    NEGATIVE = "NEGATIVE"

class CallAnalysis(BaseModel):
    # Extracted Information
    customer_name: Optional[str] = None
    nik: Optional[str] = None
    loan_amount: Optional[float] = None
    tenor: Optional[int] = None
    interest_rate: Optional[float] = None
    
    # Compliance Check
    identity_verification_done: bool = False
    product_disclosure_done: bool = False
    
    # Agent Scoring (1-100)
    empathy_score: int = 0
    product_knowledge_score: int = 0
    closing_skill_score: int = 0
    
    # Sentiment Analysis
    customer_sentiment: SentimentType = SentimentType.NEUTRAL
    
    # PII Masking
    redacted_transcript: Optional[str] = None

class GeminiAnalystService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
        else:
            self.model = None
    
    async def analyze_call(self, transcript: str, redact_pii: bool = False) -> CallAnalysis:
        """Analyze call transcript and return detailed analysis"""
        
        # Extract basic info using regex first
        extracted_info = self._extract_info_regex(transcript)
        
        # Use Gemini for advanced analysis if available
        if self.model:
            gemini_analysis = await self._analyze_with_gemini(transcript)
            # Merge regex and Gemini results
            extracted_info.update(gemini_analysis)
        
        # Perform compliance check
        compliance = self._check_compliance(transcript)
        
        # Score agent performance
        scores = self._score_agent(transcript)
        
        # Analyze sentiment
        sentiment = self._analyze_sentiment(transcript)
        
        # Handle PII masking
        redacted_text = None
        if redact_pii:
            redacted_text = self._mask_pii(transcript)
        
        return CallAnalysis(
            customer_name=extracted_info.get('customer_name'),
            nik=extracted_info.get('nik'),
            loan_amount=extracted_info.get('loan_amount'),
            tenor=extracted_info.get('tenor'),
            interest_rate=extracted_info.get('interest_rate'),
            identity_verification_done=compliance['identity_verification'],
            product_disclosure_done=compliance['product_disclosure'],
            empathy_score=scores['empathy'],
            product_knowledge_score=scores['product_knowledge'],
            closing_skill_score=scores['closing_skill'],
            customer_sentiment=sentiment,
            redacted_transcript=redacted_text
        )
    
    def _extract_info_regex(self, transcript: str) -> Dict[str, Any]:
        """Extract information using regex patterns"""
        result = {}
        
        # NIK pattern (16 digits)
        nik_match = re.search(r'\b\d{16}\b', transcript)
        if nik_match:
            result['nik'] = nik_match.group()
        
        # Name pattern (after "nama" or "saya")
        name_patterns = [
            r'nama\s+(?:saya\s+)?([A-Za-z\s]+?)(?:\s|,|\.)',
            r'saya\s+([A-Za-z\s]+?)(?:\s|,|\.)',
        ]
        for pattern in name_patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                result['customer_name'] = match.group(1).strip()
                break
        
        # Loan amount (rupiah)
        amount_patterns = [
            r'(?:pinjaman|kredit|dana)\s+(?:sebesar\s+)?(?:rp\.?\s*)?(\d+(?:\.\d{3})*(?:,\d+)?)\s*(?:juta|ribu|rupiah)?',
            r'(\d+(?:\.\d{3})*(?:,\d+)?)\s*(?:juta|ribu)\s*rupiah'
        ]
        for pattern in amount_patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace('.', '').replace(',', '.')
                result['loan_amount'] = float(amount_str)
                break
        
        # Tenor (months/years)
        tenor_match = re.search(r'(\d+)\s*(?:bulan|tahun)', transcript, re.IGNORECASE)
        if tenor_match:
            result['tenor'] = int(tenor_match.group(1))
        
        # Interest rate
        rate_match = re.search(r'(\d+(?:,\d+)?)\s*(?:%|persen)', transcript, re.IGNORECASE)
        if rate_match:
            rate_str = rate_match.group(1).replace(',', '.')
            result['interest_rate'] = float(rate_str)
        
        return result
    
    async def _analyze_with_gemini(self, transcript: str) -> Dict[str, Any]:
        """Use Gemini AI for advanced analysis"""
        if not self.model:
            return {}
        
        prompt = f"""
        Analyze this Indonesian banking call transcript and extract the following information in JSON format:
        
        1. customer_name: Customer's full name
        2. nik: National ID number (16 digits)
        3. loan_amount: Loan amount in rupiah (as number)
        4. tenor: Loan tenor in months
        5. interest_rate: Interest rate percentage
        
        Transcript: {transcript}
        
        Return only valid JSON with the extracted values or null if not found.
        """
        
        try:
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            result = json.loads(response.text.strip())
            return result
        except Exception:
            return {}
    
    def _check_compliance(self, transcript: str) -> Dict[str, bool]:
        """Check compliance requirements"""
        text_lower = transcript.lower()
        
        # Identity verification keywords
        identity_keywords = [
            'verifikasi identitas', 'konfirmasi identitas', 'nik', 'ktp',
            'tanggal lahir', 'tempat lahir', 'alamat'
        ]
        identity_verification = any(keyword in text_lower for keyword in identity_keywords)
        
        # Product disclosure keywords
        disclosure_keywords = [
            'suku bunga', 'biaya admin', 'denda', 'risiko', 'syarat',
            'ketentuan', 'konsekuensi', 'penalti'
        ]
        product_disclosure = any(keyword in text_lower for keyword in disclosure_keywords)
        
        return {
            'identity_verification': identity_verification,
            'product_disclosure': product_disclosure
        }
    
    def _score_agent(self, transcript: str) -> Dict[str, int]:
        """Score agent performance"""
        text_lower = transcript.lower()
        
        # Empathy scoring
        empathy_keywords = [
            'maaf', 'terima kasih', 'saya mengerti', 'saya pahami',
            'bagaimana perasaan', 'saya bantu', 'jangan khawatir'
        ]
        empathy_score = min(100, len([k for k in empathy_keywords if k in text_lower]) * 15 + 40)
        
        # Product knowledge scoring
        knowledge_keywords = [
            'suku bunga', 'tenor', 'cicilan', 'agunan', 'syarat',
            'dokumen', 'proses', 'persetujuan', 'analisa'
        ]
        knowledge_score = min(100, len([k for k in knowledge_keywords if k in text_lower]) * 12 + 30)
        
        # Closing skill scoring
        closing_keywords = [
            'apakah bapak/ibu setuju', 'bagaimana keputusan', 'mari kita lanjutkan',
            'langkah selanjutnya', 'proses aplikasi', 'dokumen yang diperlukan'
        ]
        closing_score = min(100, len([k for k in closing_keywords if k in text_lower]) * 20 + 35)
        
        return {
            'empathy': empathy_score,
            'product_knowledge': knowledge_score,
            'closing_skill': closing_score
        }
    
    def _analyze_sentiment(self, transcript: str) -> SentimentType:
        """Analyze customer sentiment"""
        text_lower = transcript.lower()
        
        positive_words = [
            'baik', 'bagus', 'setuju', 'terima kasih', 'senang',
            'puas', 'cocok', 'oke', 'ya', 'sip'
        ]
        negative_words = [
            'tidak', 'bukan', 'mahal', 'sulit', 'ribet',
            'kecewa', 'kesal', 'masalah', 'susah', 'bingung'
        ]
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count + 1:
            return SentimentType.POSITIVE
        elif negative_count > positive_count + 1:
            return SentimentType.NEGATIVE
        else:
            return SentimentType.NEUTRAL
    
    def _mask_pii(self, transcript: str) -> str:
        """Mask PII information in transcript"""
        masked_text = transcript
        
        # Mask NIK (16 digits)
        masked_text = re.sub(r'\b\d{16}\b', '[NIK_REDACTED]', masked_text)
        
        # Mask potential mother's maiden name patterns
        maiden_name_patterns = [
            r'nama\s+ibu\s+kandung\s+([A-Za-z\s]+?)(?:\s|,|\.)',
            r'ibu\s+kandung\s+([A-Za-z\s]+?)(?:\s|,|\.)'
        ]
        for pattern in maiden_name_patterns:
            masked_text = re.sub(pattern, r'nama ibu kandung [NAMA_IBU_REDACTED]', 
                               masked_text, flags=re.IGNORECASE)
        
        return masked_text
