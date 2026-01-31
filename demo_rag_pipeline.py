import asyncio
import requests
import base64
import json

# Base URL for API
BASE_URL = "http://localhost:8000"

def create_sample_document_base64(doc_type: str) -> str:
    """Create sample document content in Base64 format"""
    
    sample_docs = {
        "pdf": """PANDUAN CUSTOMER SERVICE TALKBOT
        
1. PROTOKOL GREETING
- Selalu sapa customer dengan ramah: "Selamat pagi/siang/sore"
- Ucapkan terima kasih: "Terima kasih telah menghubungi TalkBot"
- Perkenalkan diri: "Saya [nama], siap membantu Anda hari ini"

2. IDENTIFIKASI KEBUTUHAN
- Dengarkan keluhan customer dengan seksama
- Ajukan pertanyaan klarifikasi: "Bisa dijelaskan lebih detail?"
- Catat informasi penting untuk follow-up

3. PENYELESAIAN MASALAH
- Berikan solusi yang tepat dan cepat
- Jelaskan langkah-langkah dengan jelas
- Pastikan customer memahami: "Apakah sudah jelas?"

4. PENUTUPAN
- Konfirmasi: "Apakah ada yang bisa saya bantu lagi?"
- Ucapkan terima kasih dan salam penutup
""",
        "txt": """FAQ PRODUK PERBANKAN TALKBOT

Q: Bagaimana cara membuka rekening tabungan?
A: Customer dapat membuka rekening dengan membawa KTP asli, NPWP, dan setoran awal minimum Rp 500.000. Proses pembukaan memakan waktu 15-30 menit.

Q: Berapa biaya administrasi bulanan rekening?
A: Biaya administrasi Rp 15.000 per bulan untuk tabungan reguler, Rp 25.000 untuk tabungan premium.

Q: Bagaimana prosedur pengajuan kredit?
A: Silakan bawa dokumen: KTP, slip gaji 3 bulan terakhir, rekening koran, NPWP. Tim kredit akan melakukan analisis dalam 3-5 hari kerja.

Q: Jam operasional layanan?
A: Senin-Jumat 08:00-15:00, Sabtu 08:00-12:00. Call center 24/7.

Q: Cara mengaktifkan mobile banking?
A: Datang ke cabang dengan KTP dan buku tabungan, atau daftar online melalui website resmi bank.
""",
        "docx": """STANDAR OPERASIONAL PROSEDUR CALL CENTER

A. PERSIAPAN SEBELUM SHIFT
1. Login ke sistem CRM dan pastikan status "Available"
2. Cek update terbaru produk dan layanan
3. Siapkan script standar dan FAQ
4. Test headset dan koneksi internet

B. HANDLING PANGGILAN MASUK
1. Jawab maksimal dalam 3 ring
2. Gunakan greeting standar dengan nada ramah
3. Identifikasi customer melalui nomor telepon atau data pribadi
4. Catat semua detail percakapan di sistem CRM

C. ESCALATION PROCEDURE
1. Masalah teknis → Transfer ke IT Support
2. Komplain produk → Transfer ke Product Manager  
3. Masalah kredit → Transfer ke Credit Officer
4. Keluhan serius → Escalate ke Supervisor

D. AFTER CALL WORK
1. Update status customer di CRM
2. Set reminder untuk follow-up jika diperlukan
3. Dokumentasikan outcome dan next action
4. Update knowledge base jika ada info baru
"""
    }
    
    content = sample_docs.get(doc_type, "Sample document content")
    return base64.b64encode(content.encode('utf-8')).decode('utf-8')

async def demo_rag_pipeline():
    """Demo RAG knowledge base pipeline"""
    
    print("🧠 TalkBot RAG Knowledge Base Pipeline Demo")
    print("=" * 60)
    
    # 1. Login
    print("\n🔐 1. Authentication")
    login_data = {"username": "demo_user", "password": "demo123"}
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            token = token_data["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("✅ Login successful")
        else:
            print("❌ Login failed - using demo without auth")
            headers = {}
    except Exception as e:
        print(f"❌ Login error: {e}")
        headers = {}
    
    # 2. Create Knowledge Base
    print("\n📚 2. Creating Knowledge Base")
    
    kb_data = {
        "name": "TalkBot Customer Service KB",
        "description": "Knowledge base for customer service transcription enhancement",
        "embedding_model": "sentence-transformers",
        "chunk_size": 512,
        "chunk_overlap": 50
    }
    
    kb_id = None
    try:
        response = requests.post(f"{BASE_URL}/rag/knowledge-bases", json=kb_data, headers=headers)
        if response.status_code == 200:
            kb_info = response.json()
            kb_id = kb_info["id"]
            print(f"✅ Knowledge Base created: {kb_info['name']} (ID: {kb_id})")
            print(f"   📊 Chunk size: {kb_info['chunk_size']}")
            print(f"   🔄 Overlap: {kb_info['chunk_overlap']}")
        else:
            print(f"❌ KB creation failed: {response.text}")
    except Exception as e:
        print(f"❌ KB creation error: {e}")
    
    # 3. Upload Documents
    print("\n📤 3. Document Upload & Processing")
    
    documents = [
        {
            "filename": "customer_service_guide.pdf",
            "file_content": create_sample_document_base64("pdf"),
            "knowledge_base_id": kb_id,
            "metadata": {"category": "guidelines", "department": "customer_service"}
        },
        {
            "filename": "banking_faq.txt",
            "file_content": create_sample_document_base64("txt"),
            "knowledge_base_id": kb_id,
            "metadata": {"category": "faq", "department": "products"}
        },
        {
            "filename": "call_center_sop.docx",
            "file_content": create_sample_document_base64("docx"),
            "knowledge_base_id": kb_id,
            "metadata": {"category": "procedures", "department": "operations"}
        }
    ]
    
    doc_ids = []
    
    for doc in documents:
        try:
            response = requests.post(f"{BASE_URL}/rag/documents/upload", json=doc, headers=headers)
            if response.status_code == 200:
                doc_info = response.json()
                doc_ids.append(doc_info["id"])
                print(f"✅ Document uploaded: {doc_info['filename']} (ID: {doc_info['id']})")
                print(f"   📊 Size: {doc_info['file_size']} bytes")
                print(f"   🔄 Status: {doc_info['status']}")
            else:
                print(f"❌ Upload failed: {response.text}")
        except Exception as e:
            print(f"❌ Upload error: {e}")
    
    # 4. Monitor Processing
    print("\n🔍 4. Processing Monitoring")
    
    for i in range(8):  # Monitor for up to 8 iterations
        print(f"\n⏱️  Check #{i+1}")
        
        try:
            response = requests.get(f"{BASE_URL}/rag/documents", headers=headers)
            if response.status_code == 200:
                documents = response.json()
                
                processing_complete = True
                for doc in documents[:3]:  # Show first 3 documents
                    print(f"📄 {doc['filename']}")
                    print(f"   📊 Status: {doc['status']}")
                    print(f"   🔄 Stage: {doc['processing_stage']}")
                    
                    if doc['status'] == 'indexed':
                        print(f"   ✅ Chunks: {doc['chunk_count']}")
                        if doc['processing_time']:
                            print(f"   ⏱️  Time: {doc['processing_time']:.1f}s")
                    elif doc['status'] == 'failed':
                        print(f"   ❌ Error: {doc.get('error_message', 'Unknown')}")
                    elif doc['status'] in ['uploaded', 'processing']:
                        processing_complete = False
                    
                    print()
                
                if processing_complete:
                    print("✅ All documents processed!")
                    break
            
        except Exception as e:
            print(f"❌ Monitoring error: {e}")
        
        await asyncio.sleep(2)  # Wait 2 seconds between checks
    
    # 5. RAG Query Testing
    print("\n🔍 5. RAG Query Testing")
    
    # Test queries for transcription enhancement
    test_queries = [
        {
            "query_text": "selamat pagi terima kasih sudah menghubungi kami",
            "query_type": "transcription_enhancement",
            "knowledge_base_id": kb_id,
            "description": "Standard greeting transcription"
        },
        {
            "query_text": "saya mau buka rekening tabungan baru",
            "query_type": "transcription_enhancement", 
            "knowledge_base_id": kb_id,
            "description": "Account opening request"
        },
        {
            "query_text": "berapa biaya admin per bulan untuk rekening",
            "query_type": "transcription_enhancement",
            "knowledge_base_id": kb_id,
            "description": "Fee inquiry"
        }
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Query {i}: {query['description']}")
        print(f"   📝 Original: {query['query_text']}")
        
        try:
            response = requests.post(f"{BASE_URL}/rag/query", json=query, headers=headers)
            if response.status_code == 200:
                result = response.json()
                
                print(f"   ✅ Enhanced: {result.get('enhanced_result', 'No enhancement')}")
                print(f"   📊 Confidence: {result.get('confidence_score', 0):.2f}")
                print(f"   🔍 Chunks Retrieved: {len(result.get('retrieved_chunks', []))}")
                print(f"   ⏱️  Processing Time: {result.get('processing_time', 0):.3f}s")
                
                # Show retrieved chunks info
                if result.get('retrieved_chunks'):
                    print(f"   📋 Top Chunks:")
                    for chunk in result['retrieved_chunks'][:2]:
                        print(f"      - Chunk {chunk['chunk_id']}: {chunk['similarity']:.3f}")
            else:
                print(f"   ❌ Query failed: {response.text}")
        
        except Exception as e:
            print(f"   ❌ Query error: {e}")
    
    # 6. System Statistics
    print("\n📊 6. RAG System Statistics")
    
    try:
        response = requests.get(f"{BASE_URL}/rag/stats", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            
            print("✅ System Overview:")
            print(f"   📄 Documents: {stats['documents']['total']} total, {stats['documents']['indexed']} indexed")
            print(f"   🧩 Chunks: {stats['chunks']['total']} total, {stats['chunks']['average_per_document']:.1f} avg/doc")
            print(f"   🔍 Queries: {stats['queries']['total']} total, {stats['queries']['transcription_enhancement']} transcription")
            
            print("\n📚 Knowledge Bases:")
            for kb in stats['knowledge_bases']:
                print(f"   - {kb['name']}: {kb['documents']} docs, {kb['chunks']} chunks")
    
    except Exception as e:
        print(f"❌ Stats error: {e}")
    
    # 7. Query History
    print("\n📋 7. Query History")
    
    try:
        response = requests.get(f"{BASE_URL}/rag/queries?limit=5", headers=headers)
        if response.status_code == 200:
            queries = response.json()
            
            print("✅ Recent Queries:")
            for query in queries:
                print(f"   🔍 {query['query_text'][:50]}...")
                print(f"      Type: {query['query_type']}, Score: {query.get('confidence_score', 0):.2f}")
                print(f"      Time: {query['created_at']}")
                print()
    
    except Exception as e:
        print(f"❌ Query history error: {e}")
    
    print("\n🏁 RAG Pipeline Demo Completed!")
    print("\n📋 Pipeline Summary:")
    print("   1️⃣  Knowledge Base Creation - Configure embedding & chunking")
    print("   2️⃣  Document Upload - Support PDF, DOCX, TXT, MD")
    print("   3️⃣  Text Extraction - Parse content from documents")
    print("   4️⃣  Text Chunking - Split into overlapping segments")
    print("   5️⃣  Embedding Generation - Vector representations")
    print("   6️⃣  Indexing - Store in searchable format")
    print("   7️⃣  Similarity Search - Find relevant context")
    print("   8️⃣  Transcription Enhancement - Improve accuracy with context")

if __name__ == "__main__":
    asyncio.run(demo_rag_pipeline())
