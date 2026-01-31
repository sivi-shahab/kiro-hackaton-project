from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import base64
import os
import time
import json
import hashlib
import re
from app.database import get_db
from app.models.rag import Document, DocumentChunk, KnowledgeBase, RAGQuery
from app.models.core import User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/rag", tags=["RAG Knowledge Base"])

# Pydantic Models
class DocumentUpload(BaseModel):
    filename: str
    file_content: str  # Base64 encoded
    knowledge_base_id: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None

class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    status: str
    processing_stage: str
    chunk_count: int
    created_at: datetime
    processed_at: Optional[datetime]

    class Config:
        from_attributes = True

class KnowledgeBaseCreate(BaseModel):
    name: str
    description: Optional[str] = None
    embedding_model: str = "sentence-transformers"
    chunk_size: int = 512
    chunk_overlap: int = 50

class KnowledgeBaseResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    embedding_model: str
    chunk_size: int
    chunk_overlap: int
    document_count: int
    chunk_count: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class RAGQueryRequest(BaseModel):
    query_text: str
    knowledge_base_id: Optional[int] = None
    query_type: str = "transcription_enhancement"
    max_chunks: int = 5

class RAGQueryResponse(BaseModel):
    id: int
    query_text: str
    enhanced_result: Optional[str]
    confidence_score: Optional[float]
    retrieved_chunks: Optional[List[Dict]]
    retrieval_time: Optional[float]
    processing_time: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True

class DocumentProcessor:
    """Document processing pipeline"""
    
    @staticmethod
    def extract_text(file_path: str, file_type: str) -> Dict[str, Any]:
        """Extract text from various document formats"""
        time.sleep(1)  # Simulate processing
        
        # Simulate text extraction based on file type
        sample_texts = {
            "pdf": """
            PANDUAN LAYANAN CUSTOMER SERVICE
            
            1. GREETING PROTOCOL
            - Selalu sapa customer dengan ramah
            - Ucapkan terima kasih telah menghubungi
            - Perkenalkan diri dan perusahaan
            
            2. IDENTIFIKASI MASALAH
            - Dengarkan keluhan customer dengan seksama
            - Ajukan pertanyaan klarifikasi jika diperlukan
            - Catat detail masalah untuk follow-up
            
            3. PENYELESAIAN MASALAH
            - Berikan solusi yang tepat dan cepat
            - Jelaskan langkah-langkah dengan jelas
            - Pastikan customer memahami solusi
            
            4. CLOSING PROTOCOL
            - Konfirmasi apakah masalah sudah teratasi
            - Tawarkan bantuan tambahan jika diperlukan
            - Ucapkan terima kasih dan salam penutup
            """,
            "docx": """
            PROSEDUR STANDAR OPERASIONAL CALL CENTER
            
            A. PERSIAPAN SEBELUM PANGGILAN
            1. Pastikan sistem CRM sudah aktif
            2. Siapkan script dan FAQ terbaru
            3. Cek koneksi internet dan headset
            
            B. SELAMA PANGGILAN
            1. Jawab dalam 3 ring maksimal
            2. Gunakan nada suara yang profesional
            3. Catat semua informasi penting
            4. Escalate ke supervisor jika diperlukan
            
            C. SETELAH PANGGILAN
            1. Update status customer di CRM
            2. Buat follow-up reminder jika perlu
            3. Dokumentasikan hasil panggilan
            """,
            "txt": """
            FAQ PRODUK PERBANKAN
            
            Q: Bagaimana cara membuka rekening baru?
            A: Customer dapat membuka rekening dengan membawa KTP, NPWP, dan setoran awal minimum Rp 500.000
            
            Q: Berapa biaya administrasi bulanan?
            A: Biaya administrasi Rp 15.000 per bulan untuk rekening tabungan reguler
            
            Q: Bagaimana cara mengajukan kredit?
            A: Silakan bawa dokumen lengkap: KTP, slip gaji, rekening koran 3 bulan terakhir
            
            Q: Jam operasional bank?
            A: Senin-Jumat 08:00-15:00, Sabtu 08:00-12:00
            """
        }
        
        extracted_text = sample_texts.get(file_type, "Sample document content for processing.")
        
        return {
            "success": True,
            "text": extracted_text,
            "page_count": 3,
            "word_count": len(extracted_text.split()),
            "metadata": {
                "extraction_method": f"{file_type}_parser",
                "language": "id",
                "encoding": "utf-8"
            }
        }
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> List[Dict[str, Any]]:
        """Split text into chunks with overlap"""
        time.sleep(0.5)  # Simulate processing
        
        # Simple sentence-based chunking
        sentences = re.split(r'[.!?]+', text)
        chunks = []
        current_chunk = ""
        chunk_index = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # Check if adding sentence exceeds chunk size
            if len(current_chunk + sentence) > chunk_size and current_chunk:
                # Save current chunk
                chunks.append({
                    "index": chunk_index,
                    "content": current_chunk.strip(),
                    "content_hash": hashlib.sha256(current_chunk.encode()).hexdigest(),
                    "word_count": len(current_chunk.split()),
                    "char_count": len(current_chunk)
                })
                
                # Start new chunk with overlap
                overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                current_chunk = overlap_text + " " + sentence
                chunk_index += 1
            else:
                current_chunk += " " + sentence
        
        # Add final chunk
        if current_chunk.strip():
            chunks.append({
                "index": chunk_index,
                "content": current_chunk.strip(),
                "content_hash": hashlib.sha256(current_chunk.encode()).hexdigest(),
                "word_count": len(current_chunk.split()),
                "char_count": len(current_chunk)
            })
        
        return chunks
    
    @staticmethod
    def generate_embeddings(chunks: List[Dict[str, Any]], model: str = "sentence-transformers") -> List[Dict[str, Any]]:
        """Generate embeddings for text chunks"""
        time.sleep(len(chunks) * 0.1)  # Simulate embedding generation
        
        # Simulate embedding vectors (in production, use actual embedding model)
        import random
        
        for chunk in chunks:
            # Generate fake 384-dimensional embedding
            embedding = [random.uniform(-1, 1) for _ in range(384)]
            chunk["embedding"] = embedding
            chunk["embedding_model"] = model
        
        return chunks

class RAGRetriever:
    """RAG retrieval and enhancement system"""
    
    @staticmethod
    def similarity_search(query_embedding: List[float], chunk_embeddings: List[Dict], top_k: int = 5) -> List[Dict]:
        """Find most similar chunks using cosine similarity"""
        import math
        
        def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
            dot_product = sum(a * b for a, b in zip(vec1, vec2))
            magnitude1 = math.sqrt(sum(a * a for a in vec1))
            magnitude2 = math.sqrt(sum(a * a for a in vec2))
            
            if magnitude1 == 0 or magnitude2 == 0:
                return 0
            
            return dot_product / (magnitude1 * magnitude2)
        
        # Calculate similarities
        similarities = []
        for chunk in chunk_embeddings:
            if chunk.get("embedding"):
                similarity = cosine_similarity(query_embedding, chunk["embedding"])
                similarities.append({
                    "chunk_id": chunk["id"],
                    "content": chunk["content"],
                    "similarity": similarity,
                    "metadata": chunk.get("metadata", {})
                })
        
        # Sort by similarity and return top_k
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        return similarities[:top_k]
    
    @staticmethod
    def enhance_transcription(original_text: str, context_chunks: List[Dict]) -> Dict[str, Any]:
        """Enhance transcription using retrieved context"""
        time.sleep(1)  # Simulate processing
        
        # Simulate transcription enhancement
        enhanced_text = original_text
        corrections = []
        confidence_boost = 0.0
        
        # Look for domain-specific terms in context
        domain_terms = {
            "rekening": "account",
            "tabungan": "savings",
            "kredit": "credit",
            "administrasi": "administration",
            "customer": "customer",
            "layanan": "service"
        }
        
        for chunk in context_chunks:
            chunk_content = chunk["content"].lower()
            
            # Find domain terms in context
            for indonesian, english in domain_terms.items():
                if indonesian in chunk_content and indonesian in original_text.lower():
                    # Boost confidence for domain-specific terms
                    confidence_boost += 0.1
                    corrections.append({
                        "term": indonesian,
                        "context": "Found in knowledge base",
                        "confidence": chunk["similarity"]
                    })
        
        # Simulate grammar and context corrections
        if "terima kasih" in original_text.lower():
            enhanced_text = enhanced_text.replace("terimakasih", "terima kasih")
            corrections.append({
                "original": "terimakasih",
                "corrected": "terima kasih",
                "reason": "Standard greeting format"
            })
        
        return {
            "enhanced_text": enhanced_text,
            "corrections": corrections,
            "confidence_score": min(0.95, 0.7 + confidence_boost),
            "context_used": len(context_chunks),
            "enhancement_type": "domain_aware_correction"
        }

async def process_document_pipeline(document_id: int, file_path: str, knowledge_base_id: Optional[int], db: Session):
    """Background task for document processing pipeline"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        return
    
    start_time = time.time()
    processor = DocumentProcessor()
    
    try:
        # Update status
        document.status = "processing"
        document.processing_stage = "extraction"
        db.commit()
        
        # Step 1: Text Extraction
        extraction_result = processor.extract_text(file_path, document.file_type)
        if not extraction_result["success"]:
            raise Exception("Text extraction failed")
        
        document.extracted_text = extraction_result["text"]
        document.doc_metadata = extraction_result["metadata"]
        db.commit()
        
        # Step 2: Text Chunking
        document.processing_stage = "chunking"
        db.commit()
        
        kb = None
        if knowledge_base_id:
            kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == knowledge_base_id).first()
        
        chunk_size = kb.chunk_size if kb else 512
        chunk_overlap = kb.chunk_overlap if kb else 50
        
        chunks = processor.chunk_text(extraction_result["text"], chunk_size, chunk_overlap)
        
        # Step 3: Generate Embeddings
        document.processing_stage = "embedding"
        db.commit()
        
        embedding_model = kb.embedding_model if kb else "sentence-transformers"
        chunks_with_embeddings = processor.generate_embeddings(chunks, embedding_model)
        
        # Step 4: Store Chunks
        document.processing_stage = "indexing"
        db.commit()
        
        for chunk_data in chunks_with_embeddings:
            chunk = DocumentChunk(
                document_id=document.id,
                chunk_index=chunk_data["index"],
                content=chunk_data["content"],
                content_hash=chunk_data["content_hash"],
                embedding_vector=chunk_data["embedding"],
                embedding_model=embedding_model
            )
            db.add(chunk)
        
        # Update document
        document.status = "indexed"
        document.chunk_count = len(chunks_with_embeddings)
        document.embedding_model = embedding_model
        document.processing_time = time.time() - start_time
        document.processed_at = datetime.now()
        
        # Update knowledge base stats
        if kb:
            kb.document_count += 1
            kb.chunk_count += len(chunks_with_embeddings)
            kb.total_tokens += sum(chunk["word_count"] for chunk in chunks_with_embeddings)
            kb.updated_at = datetime.now()
        
        db.commit()
        
    except Exception as e:
        document.status = "failed"
        document.error_message = str(e)
        document.processing_time = time.time() - start_time
        db.commit()

# Knowledge Base Endpoints
@router.post("/knowledge-bases", response_model=KnowledgeBaseResponse)
async def create_knowledge_base(
    kb_data: KnowledgeBaseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new knowledge base"""
    
    kb = KnowledgeBase(
        name=kb_data.name,
        description=kb_data.description,
        embedding_model=kb_data.embedding_model,
        chunk_size=kb_data.chunk_size,
        chunk_overlap=kb_data.chunk_overlap
    )
    
    db.add(kb)
    db.commit()
    db.refresh(kb)
    
    return kb

@router.get("/knowledge-bases", response_model=List[KnowledgeBaseResponse])
async def get_knowledge_bases(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all knowledge bases"""
    
    return db.query(KnowledgeBase).all()

# Document Endpoints
@router.post("/documents/upload", response_model=DocumentResponse)
async def upload_document(
    doc_data: DocumentUpload,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload document and start processing pipeline"""
    
    try:
        # Decode file content
        file_content = base64.b64decode(doc_data.file_content)
        
        # Determine file type
        file_ext = doc_data.filename.split('.')[-1].lower()
        if file_ext not in ['pdf', 'docx', 'txt', 'md']:
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        # Save file
        upload_dir = "uploads/documents"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, doc_data.filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Create document record
        document = Document(
            filename=doc_data.filename,
            original_filename=doc_data.filename,
            file_type=file_ext,
            file_size=len(file_content),
            doc_metadata=doc_data.metadata or {}
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Start background processing
        background_tasks.add_task(
            process_document_pipeline, 
            document.id, 
            file_path, 
            doc_data.knowledge_base_id,
            db
        )
        
        return document
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Upload failed: {str(e)}")

@router.get("/documents", response_model=List[DocumentResponse])
async def get_documents(
    status: Optional[str] = None,
    knowledge_base_id: Optional[int] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get documents"""
    
    query = db.query(Document)
    
    if status:
        query = query.filter(Document.status == status)
    
    return query.order_by(Document.created_at.desc()).limit(limit).all()

# RAG Query Endpoints
@router.post("/query", response_model=RAGQueryResponse)
async def rag_query(
    query_data: RAGQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Perform RAG query for transcription enhancement"""
    
    start_time = time.time()
    retriever = RAGRetriever()
    
    try:
        # Generate query embedding (simulate)
        import random
        query_embedding = [random.uniform(-1, 1) for _ in range(384)]
        
        # Get chunks from knowledge base
        query = db.query(DocumentChunk)
        if query_data.knowledge_base_id:
            # Filter by knowledge base (would need document-kb relationship in production)
            pass
        
        chunks = query.limit(100).all()  # Get sample chunks
        
        # Convert to format for similarity search
        chunk_data = []
        for chunk in chunks:
            chunk_data.append({
                "id": chunk.id,
                "content": chunk.content,
                "embedding": chunk.embedding_vector,
                "metadata": {
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index
                }
            })
        
        retrieval_start = time.time()
        
        # Perform similarity search
        similar_chunks = retriever.similarity_search(
            query_embedding, 
            chunk_data, 
            query_data.max_chunks
        )
        
        retrieval_time = time.time() - retrieval_start
        
        # Enhance transcription if query type is transcription_enhancement
        enhanced_result = None
        confidence_score = None
        
        if query_data.query_type == "transcription_enhancement":
            enhancement = retriever.enhance_transcription(query_data.query_text, similar_chunks)
            enhanced_result = enhancement["enhanced_text"]
            confidence_score = enhancement["confidence_score"]
        
        # Create query record
        rag_query = RAGQuery(
            knowledge_base_id=query_data.knowledge_base_id,
            query_text=query_data.query_text,
            query_type=query_data.query_type,
            retrieved_chunks=[
                {"chunk_id": chunk["chunk_id"], "similarity": chunk["similarity"]}
                for chunk in similar_chunks
            ],
            enhanced_result=enhanced_result,
            confidence_score=confidence_score,
            retrieval_time=retrieval_time,
            processing_time=time.time() - start_time
        )
        
        db.add(rag_query)
        db.commit()
        db.refresh(rag_query)
        
        return rag_query
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG query failed: {str(e)}")

@router.get("/queries", response_model=List[RAGQueryResponse])
async def get_rag_queries(
    knowledge_base_id: Optional[int] = None,
    query_type: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get RAG query history"""
    
    query = db.query(RAGQuery)
    
    if knowledge_base_id:
        query = query.filter(RAGQuery.knowledge_base_id == knowledge_base_id)
    
    if query_type:
        query = query.filter(RAGQuery.query_type == query_type)
    
    return query.order_by(RAGQuery.created_at.desc()).limit(limit).all()

@router.get("/stats")
async def get_rag_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get RAG system statistics"""
    
    total_documents = db.query(Document).count()
    indexed_documents = db.query(Document).filter(Document.status == "indexed").count()
    total_chunks = db.query(DocumentChunk).count()
    total_queries = db.query(RAGQuery).count()
    
    knowledge_bases = db.query(KnowledgeBase).all()
    
    return {
        "documents": {
            "total": total_documents,
            "indexed": indexed_documents,
            "processing": total_documents - indexed_documents
        },
        "chunks": {
            "total": total_chunks,
            "average_per_document": total_chunks / max(indexed_documents, 1)
        },
        "queries": {
            "total": total_queries,
            "transcription_enhancement": db.query(RAGQuery).filter(
                RAGQuery.query_type == "transcription_enhancement"
            ).count()
        },
        "knowledge_bases": [
            {
                "id": kb.id,
                "name": kb.name,
                "documents": kb.document_count,
                "chunks": kb.chunk_count
            }
            for kb in knowledge_bases
        ]
    }
