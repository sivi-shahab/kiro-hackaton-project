from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Float, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)  # pdf, docx, txt, md
    file_size = Column(Integer)  # bytes
    
    # Processing status
    status = Column(String(50), default="uploaded")  # uploaded, processing, indexed, failed
    processing_stage = Column(String(50), default="extraction")  # extraction, chunking, embedding, indexing
    
    # Content
    extracted_text = Column(Text)
    doc_metadata = Column(JSON)
    
    # Processing results
    chunk_count = Column(Integer, default=0)
    embedding_model = Column(String(100))
    processing_time = Column(Float)
    error_message = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    processed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<Document(filename='{self.filename}', status='{self.status}')>"

class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    
    # Content
    content = Column(Text, nullable=False)
    content_hash = Column(String(64))  # SHA256 hash for deduplication
    
    # Metadata
    page_number = Column(Integer)
    section_title = Column(String(500))
    chunk_type = Column(String(50), default="text")  # text, table, header
    
    # Embeddings (stored as JSON for simplicity)
    embedding_vector = Column(JSON)  # In production, use vector database
    embedding_model = Column(String(100))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<DocumentChunk(doc_id={self.document_id}, index={self.chunk_index})>"

class KnowledgeBase(Base):
    __tablename__ = "knowledge_bases"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    
    # Configuration
    embedding_model = Column(String(100), default="sentence-transformers")
    chunk_size = Column(Integer, default=512)
    chunk_overlap = Column(Integer, default=50)
    
    # Statistics
    document_count = Column(Integer, default=0)
    chunk_count = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    
    # Status
    status = Column(String(50), default="active")  # active, inactive
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<KnowledgeBase(name='{self.name}', docs={self.document_count})>"

class RAGQuery(Base):
    __tablename__ = "rag_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    knowledge_base_id = Column(Integer)
    
    # Query details
    query_text = Column(Text, nullable=False)
    query_type = Column(String(50), default="transcription_enhancement")  # transcription_enhancement, qa, search
    
    # Results
    retrieved_chunks = Column(JSON)  # List of chunk IDs and scores
    enhanced_result = Column(Text)
    confidence_score = Column(Float)
    
    # Performance
    retrieval_time = Column(Float)
    processing_time = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<RAGQuery(query='{self.query_text[:50]}...', score={self.confidence_score})>"
