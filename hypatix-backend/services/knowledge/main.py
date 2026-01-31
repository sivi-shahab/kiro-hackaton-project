from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from pydantic import BaseModel
from typing import List, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import get_db
from shared.auth import get_current_user
from shared.knowledge import KnowledgeDocument, KnowledgeChunk
from shared.document_processor import DocumentProcessor
from shared.middleware import add_middleware

# Schemas
class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    chunk_count: int
    created_at: str

class SearchRequest(BaseModel):
    query: str
    limit: Optional[int] = 10

class SearchResult(BaseModel):
    document_id: int
    filename: str
    chunk_text: str
    relevance_score: float

# App
app = FastAPI(title="Hypatix.AI Knowledge Base", version="1.0.0")
add_middleware(app, "knowledge-service")

processor = DocumentProcessor()

# Routes
@app.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload and process document for knowledge base"""
    
    # Validate file type
    allowed_types = ["pdf", "xlsx", "xls", "docx"]
    file_ext = file.filename.split(".")[-1].lower()
    
    if file_ext not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type. Allowed: {allowed_types}"
        )
    
    # Read file content
    content = await file.read()
    file_size = len(content)
    
    # Validate file size (max 10MB)
    if file_size > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")
    
    try:
        # Extract text
        extracted_text = processor.extract_text(content, file_ext)
        
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="No text could be extracted from file")
        
        # Save document
        document = KnowledgeDocument(
            filename=file.filename,
            file_type=file_ext,
            file_size=file_size,
            extracted_text=extracted_text,
            upload_user_id=user.get("id")
        )
        
        db.add(document)
        await db.flush()  # Get document ID
        
        # Create chunks
        chunks = processor.chunk_text(extracted_text)
        
        for i, chunk_text in enumerate(chunks):
            chunk = KnowledgeChunk(
                document_id=document.id,
                chunk_text=chunk_text,
                chunk_index=i
            )
            db.add(chunk)
        
        await db.commit()
        await db.refresh(document)
        
        return DocumentResponse(
            id=document.id,
            filename=document.filename,
            file_type=document.file_type,
            file_size=document.file_size,
            chunk_count=len(chunks),
            created_at=document.created_at.isoformat()
        )
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.get("/documents", response_model=List[DocumentResponse])
async def list_documents(
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List uploaded documents"""
    
    # Get documents with chunk count
    query = select(
        KnowledgeDocument,
        func.count(KnowledgeChunk.id).label("chunk_count")
    ).outerjoin(
        KnowledgeChunk, KnowledgeDocument.id == KnowledgeChunk.document_id
    ).group_by(
        KnowledgeDocument.id
    ).order_by(
        desc(KnowledgeDocument.created_at)
    ).offset(offset).limit(limit)
    
    result = await db.execute(query)
    documents = result.all()
    
    return [
        DocumentResponse(
            id=doc.id,
            filename=doc.filename,
            file_type=doc.file_type,
            file_size=doc.file_size,
            chunk_count=chunk_count,
            created_at=doc.created_at.isoformat()
        )
        for doc, chunk_count in documents
    ]

@app.post("/search", response_model=List[SearchResult])
async def search_knowledge(
    request: SearchRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Search through knowledge base (simplified text matching)"""
    
    # Simple text search (in production, use vector similarity)
    query = select(
        KnowledgeChunk.document_id,
        KnowledgeDocument.filename,
        KnowledgeChunk.chunk_text
    ).join(
        KnowledgeDocument, KnowledgeChunk.document_id == KnowledgeDocument.id
    ).where(
        KnowledgeChunk.chunk_text.ilike(f"%{request.query}%")
    ).limit(request.limit)
    
    result = await db.execute(query)
    matches = result.all()
    
    # Calculate simple relevance score
    search_results = []
    for doc_id, filename, chunk_text in matches:
        # Simple scoring based on query term frequency
        query_lower = request.query.lower()
        chunk_lower = chunk_text.lower()
        score = chunk_lower.count(query_lower) / len(chunk_text) * 100
        
        search_results.append(SearchResult(
            document_id=doc_id,
            filename=filename,
            chunk_text=chunk_text[:500] + "..." if len(chunk_text) > 500 else chunk_text,
            relevance_score=round(score, 2)
        ))
    
    # Sort by relevance score
    search_results.sort(key=lambda x: x.relevance_score, reverse=True)
    
    return search_results

@app.get("/documents/{document_id}/text")
async def get_document_text(
    document_id: int,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get full extracted text from document"""
    
    query = select(KnowledgeDocument).where(KnowledgeDocument.id == document_id)
    result = await db.execute(query)
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "document_id": document.id,
        "filename": document.filename,
        "extracted_text": document.extracted_text
    }

@app.delete("/documents/{document_id}")
async def delete_document(
    document_id: int,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete document and its chunks"""
    
    # Delete chunks first
    await db.execute(
        KnowledgeChunk.__table__.delete().where(KnowledgeChunk.document_id == document_id)
    )
    
    # Delete document
    result = await db.execute(
        KnowledgeDocument.__table__.delete().where(KnowledgeDocument.id == document_id)
    )
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Document not found")
    
    await db.commit()
    return {"message": "Document deleted successfully"}

@app.get("/stats")
async def get_knowledge_stats(
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get knowledge base statistics"""
    
    # Count documents and chunks
    doc_count = await db.scalar(select(func.count(KnowledgeDocument.id)))
    chunk_count = await db.scalar(select(func.count(KnowledgeChunk.id)))
    
    return {
        "total_documents": doc_count,
        "total_chunks": chunk_count,
        "supported_formats": ["PDF", "Excel", "Word"],
        "max_file_size": "10MB"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "knowledge"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8007)
