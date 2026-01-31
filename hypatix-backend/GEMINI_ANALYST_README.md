# GeminiAnalystService

Service Python asinkron untuk menganalisis transkrip panggilan perbankan menggunakan Google Gemini AI dan regex pattern matching.

## Fitur Utama

### 1. Extract Info
Mengekstrak informasi penting dari transkrip:
- **Nama Nasabah**: Menggunakan pattern "nama saya" atau "saya [nama]"
- **NIK**: Pattern 16 digit angka
- **Nominal Pinjaman**: Pattern rupiah dengan berbagai format
- **Tenor**: Pattern bulan/tahun
- **Suku Bunga**: Pattern persentase

### 2. Compliance Check
Validasi kepatuhan prosedur:
- **Identity Verification**: Mencari kata kunci verifikasi identitas
- **Product Disclosure**: Mencari kata kunci pengungkapan produk

### 3. Agent Scoring (1-100)
Penilaian performa agen:
- **Empathy Score**: Berdasarkan kata-kata empati
- **Product Knowledge Score**: Berdasarkan pengetahuan produk
- **Closing Skill Score**: Berdasarkan kemampuan closing

### 4. Sentiment Analysis
Analisis sentimen nasabah:
- **POSITIVE**: Kata-kata positif dominan
- **NEUTRAL**: Seimbang atau netral
- **NEGATIVE**: Kata-kata negatif dominan

### 5. PII Masking
Penyensoran informasi pribadi:
- **NIK**: Diganti dengan `[NIK_REDACTED]`
- **Nama Ibu Kandung**: Diganti dengan `[NAMA_IBU_REDACTED]`

## Penggunaan

### Instalasi Dependencies
```bash
pip install google-generativeai
```

### Environment Variables
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

### Contoh Penggunaan
```python
from shared.gemini_analyst import GeminiAnalystService

# Initialize service
service = GeminiAnalystService()

# Analyze transcript
transcript = "Agen: Selamat pagi, dengan Bapak Ahmad? Nasabah: Ya, NIK saya 3201234567890123..."
analysis = await service.analyze_call(transcript, redact_pii=True)

print(analysis.customer_name)  # "Ahmad"
print(analysis.nik)           # "3201234567890123"
print(analysis.empathy_score) # 75
```

### API Endpoint
```bash
POST /analyze-call
{
  "transcript": "transkrip panggilan...",
  "redact_pii": true
}
```

## Output JSON Schema

```json
{
  "customer_name": "Ahmad Wijaya",
  "nik": "3201234567890123",
  "loan_amount": 50000000.0,
  "tenor": 24,
  "interest_rate": 12.0,
  "identity_verification_done": true,
  "product_disclosure_done": true,
  "empathy_score": 85,
  "product_knowledge_score": 78,
  "closing_skill_score": 92,
  "customer_sentiment": "POSITIVE",
  "redacted_transcript": "Agen: Selamat pagi, dengan Bapak Ahmad Wijaya? Nasabah: Ya, NIK saya [NIK_REDACTED]..."
}
```

## Testing

Jalankan test script:
```bash
cd hypatix-backend
python test_gemini_analyst.py
```

## Implementasi Teknis

### Dual Analysis Approach
1. **Regex Pattern Matching**: Ekstraksi cepat untuk pattern yang dapat diprediksi
2. **Gemini AI Analysis**: Analisis mendalam untuk konteks yang kompleks

### Scoring Algorithm
- **Empathy**: Menghitung kata kunci empati × 15 + base 40
- **Product Knowledge**: Menghitung kata kunci produk × 12 + base 30  
- **Closing Skill**: Menghitung kata kunci closing × 20 + base 35

### Sentiment Analysis
- Membandingkan jumlah kata positif vs negatif
- Threshold ±1 untuk menentukan sentiment

## Integrasi dengan Audit Service

Service ini terintegrasi dengan modul Audit melalui endpoint `/analyze-call` yang memerlukan autentikasi admin.

## Error Handling

- Fallback ke regex jika Gemini AI tidak tersedia
- Graceful degradation untuk semua fitur
- Comprehensive error logging
