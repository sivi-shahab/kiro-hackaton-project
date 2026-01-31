#!/usr/bin/env python3
"""
Test script for GeminiAnalystService
"""
import asyncio
import json
from shared.gemini_analyst import GeminiAnalystService

async def test_gemini_analyst():
    # Sample Indonesian banking call transcript
    sample_transcript = """
    Agen: Selamat pagi, dengan Bapak Ahmad Wijaya?
    Nasabah: Ya, benar. Saya Ahmad Wijaya.
    Agen: Baik Pak Ahmad, saya dari Bank XYZ. Untuk verifikasi identitas, boleh saya minta NIK Bapak?
    Nasabah: NIK saya 3201234567890123.
    Agen: Terima kasih. Bapak tertarik dengan pinjaman sebesar 50 juta rupiah dengan tenor 24 bulan?
    Nasabah: Ya, saya butuh dana untuk usaha. Berapa suku bunganya?
    Agen: Suku bunga kami 12% per tahun Pak. Ada biaya admin 2% dari pinjaman dan denda keterlambatan 5% per bulan.
    Nasabah: Hmm, agak mahal ya. Tapi oke lah, saya setuju.
    Agen: Baik Pak Ahmad, mari kita lanjutkan proses aplikasinya. Dokumen yang diperlukan adalah KTP, slip gaji, dan rekening koran.
    """
    
    # Initialize service
    service = GeminiAnalystService()
    
    # Test without PII redaction
    print("=== Analysis without PII redaction ===")
    analysis = await service.analyze_call(sample_transcript, redact_pii=False)
    print(json.dumps(analysis.model_dump(), indent=2, ensure_ascii=False))
    
    print("\n=== Analysis with PII redaction ===")
    analysis_redacted = await service.analyze_call(sample_transcript, redact_pii=True)
    print(json.dumps(analysis_redacted.model_dump(), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    asyncio.run(test_gemini_analyst())
