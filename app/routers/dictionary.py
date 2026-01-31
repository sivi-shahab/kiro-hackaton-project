from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import time
import json
from app.database import get_db
from app.models.dictionary import Dictionary, DictionaryEntry, ContextTemplate, ProcessingContext
from app.models.core import User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/dictionary", tags=["Dictionary & Context Management"])

# Pydantic Models
class DictionaryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: str = "general"
    language: str = "id-ID"
    priority: int = 1

class DictionaryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    category: str
    language: str
    is_active: bool
    priority: int
    word_count: int
    usage_count: int
    created_at: datetime

    class Config:
        from_attributes = True

class DictionaryEntryCreate(BaseModel):
    dictionary_id: int
    word: str
    pronunciation: Optional[str] = None
    definition: Optional[str] = None
    context_tags: Optional[List[str]] = None
    usage_examples: Optional[List[str]] = None
    synonyms: Optional[List[str]] = None
    common_mishears: Optional[List[str]] = None
    word_type: Optional[str] = None
    correction_weight: float = 1.0
    confidence_boost: float = 0.1

class DictionaryEntryResponse(BaseModel):
    id: int
    dictionary_id: int
    word: str
    pronunciation: Optional[str]
    definition: Optional[str]
    context_tags: Optional[List[str]]
    usage_examples: Optional[List[str]]
    synonyms: Optional[List[str]]
    common_mishears: Optional[List[str]]
    word_type: Optional[str]
    correction_weight: float
    confidence_boost: float
    frequency_score: float
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ContextTemplateCreate(BaseModel):
    name: str
    description: Optional[str] = None
    template_text: str
    variables: Optional[Dict[str, str]] = None
    use_case: str = "transcription"
    category: Optional[str] = None
    priority: int = 1

class ContextTemplateResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    template_text: str
    variables: Optional[Dict[str, str]]
    use_case: str
    category: Optional[str]
    is_active: bool
    priority: int
    usage_count: int
    created_at: datetime

    class Config:
        from_attributes = True

class ContextGenerationRequest(BaseModel):
    dictionaries: Optional[List[int]] = None  # Dictionary IDs to include
    templates: Optional[List[int]] = None     # Template IDs to use
    category: Optional[str] = None            # Filter by category
    use_case: str = "transcription"           # transcription, gemini_context, correction
    max_words: int = 500                      # Maximum words in context
    include_examples: bool = True             # Include usage examples

class GeminiContextService:
    """Service for generating Gemini-compatible context from dictionaries"""
    
    @staticmethod
    def generate_context(
        dictionaries: List[Dictionary],
        entries: List[DictionaryEntry], 
        templates: List[ContextTemplate],
        config: ContextGenerationRequest
    ) -> Dict[str, Any]:
        """Generate context for Gemini processing"""
        
        start_time = time.time()
        
        # Build context sections
        context_sections = {
            "domain_vocabulary": [],
            "pronunciation_guide": [],
            "common_corrections": [],
            "usage_examples": [],
            "context_templates": []
        }
        
        # Process dictionary entries
        word_count = 0
        for entry in entries:
            if word_count >= config.max_words:
                break
                
            # Add to vocabulary
            vocab_item = {
                "word": entry.word,
                "definition": entry.definition,
                "type": entry.word_type,
                "weight": entry.correction_weight
            }
            
            if entry.pronunciation:
                vocab_item["pronunciation"] = entry.pronunciation
                context_sections["pronunciation_guide"].append({
                    "word": entry.word,
                    "pronunciation": entry.pronunciation
                })
            
            if entry.synonyms:
                vocab_item["synonyms"] = entry.synonyms
            
            context_sections["domain_vocabulary"].append(vocab_item)
            
            # Add common corrections
            if entry.common_mishears:
                for mishear in entry.common_mishears:
                    context_sections["common_corrections"].append({
                        "incorrect": mishear,
                        "correct": entry.word,
                        "confidence_boost": entry.confidence_boost
                    })
            
            # Add usage examples
            if config.include_examples and entry.usage_examples:
                for example in entry.usage_examples[:2]:  # Limit examples
                    context_sections["usage_examples"].append({
                        "word": entry.word,
                        "example": example,
                        "context_tags": entry.context_tags
                    })
            
            word_count += 1
        
        # Process templates
        for template in templates:
            context_sections["context_templates"].append({
                "name": template.name,
                "template": template.template_text,
                "variables": template.variables,
                "use_case": template.use_case
            })
        
        # Generate Gemini prompt context
        gemini_context = GeminiContextService._build_gemini_prompt(
            context_sections, 
            config.use_case
        )
        
        processing_time = time.time() - start_time
        
        return {
            "context_sections": context_sections,
            "gemini_context": gemini_context,
            "statistics": {
                "word_count": word_count,
                "dictionaries_used": len(dictionaries),
                "templates_used": len(templates),
                "context_size": len(gemini_context),
                "processing_time": processing_time
            }
        }
    
    @staticmethod
    def _build_gemini_prompt(sections: Dict[str, List], use_case: str) -> str:
        """Build Gemini-compatible prompt with context"""
        
        prompt_parts = []
        
        if use_case == "transcription":
            prompt_parts.append("""
You are an AI assistant helping with Indonesian speech-to-text transcription accuracy.
Use the following domain knowledge to improve transcription quality:
""")
        elif use_case == "gemini_context":
            prompt_parts.append("""
You are processing Indonesian audio transcriptions. Use this domain knowledge for context:
""")
        
        # Add vocabulary section
        if sections["domain_vocabulary"]:
            prompt_parts.append("\n## DOMAIN VOCABULARY:")
            for vocab in sections["domain_vocabulary"][:50]:  # Limit vocabulary
                prompt_parts.append(f"- {vocab['word']}: {vocab.get('definition', 'N/A')}")
                if vocab.get('synonyms'):
                    prompt_parts.append(f"  Synonyms: {', '.join(vocab['synonyms'])}")
        
        # Add pronunciation guide
        if sections["pronunciation_guide"]:
            prompt_parts.append("\n## PRONUNCIATION GUIDE:")
            for pron in sections["pronunciation_guide"][:20]:
                prompt_parts.append(f"- {pron['word']} → {pron['pronunciation']}")
        
        # Add common corrections
        if sections["common_corrections"]:
            prompt_parts.append("\n## COMMON CORRECTIONS:")
            for corr in sections["common_corrections"][:30]:
                prompt_parts.append(f"- '{corr['incorrect']}' → '{corr['correct']}'")
        
        # Add usage examples
        if sections["usage_examples"]:
            prompt_parts.append("\n## USAGE EXAMPLES:")
            for example in sections["usage_examples"][:15]:
                prompt_parts.append(f"- {example['word']}: {example['example']}")
        
        # Add context templates
        if sections["context_templates"]:
            prompt_parts.append("\n## CONTEXT TEMPLATES:")
            for template in sections["context_templates"]:
                prompt_parts.append(f"- {template['name']}: {template['template']}")
        
        prompt_parts.append("""
## INSTRUCTIONS:
1. Use this vocabulary to correct misrecognized words
2. Apply pronunciation rules for better accuracy
3. Consider context and domain-specific terms
4. Maintain natural Indonesian language flow
5. Prioritize words with higher correction weights
""")
        
        return "\n".join(prompt_parts)

# Dictionary Management Endpoints
@router.post("/dictionaries", response_model=DictionaryResponse)
async def create_dictionary(
    dict_data: DictionaryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new dictionary"""
    
    dictionary = Dictionary(
        name=dict_data.name,
        description=dict_data.description,
        category=dict_data.category,
        language=dict_data.language,
        priority=dict_data.priority
    )
    
    db.add(dictionary)
    db.commit()
    db.refresh(dictionary)
    
    return dictionary

@router.get("/dictionaries", response_model=List[DictionaryResponse])
async def get_dictionaries(
    category: Optional[str] = None,
    language: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dictionaries with filtering"""
    
    query = db.query(Dictionary)
    
    if category:
        query = query.filter(Dictionary.category == category)
    if language:
        query = query.filter(Dictionary.language == language)
    if is_active is not None:
        query = query.filter(Dictionary.is_active == is_active)
    
    return query.order_by(desc(Dictionary.priority), Dictionary.name).all()

@router.get("/dictionaries/{dict_id}", response_model=DictionaryResponse)
async def get_dictionary(
    dict_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific dictionary"""
    
    dictionary = db.query(Dictionary).filter(Dictionary.id == dict_id).first()
    if not dictionary:
        raise HTTPException(status_code=404, detail="Dictionary not found")
    
    return dictionary

# Dictionary Entry Management
@router.post("/entries", response_model=DictionaryEntryResponse)
async def create_dictionary_entry(
    entry_data: DictionaryEntryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add word to dictionary"""
    
    # Verify dictionary exists
    dictionary = db.query(Dictionary).filter(Dictionary.id == entry_data.dictionary_id).first()
    if not dictionary:
        raise HTTPException(status_code=404, detail="Dictionary not found")
    
    # Check for duplicate words
    existing = db.query(DictionaryEntry).filter(
        DictionaryEntry.dictionary_id == entry_data.dictionary_id,
        DictionaryEntry.word.ilike(entry_data.word)
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Word already exists in dictionary")
    
    entry = DictionaryEntry(
        dictionary_id=entry_data.dictionary_id,
        word=entry_data.word.lower().strip(),
        pronunciation=entry_data.pronunciation,
        definition=entry_data.definition,
        context_tags=entry_data.context_tags,
        usage_examples=entry_data.usage_examples,
        synonyms=entry_data.synonyms,
        common_mishears=entry_data.common_mishears,
        word_type=entry_data.word_type,
        correction_weight=entry_data.correction_weight,
        confidence_boost=entry_data.confidence_boost
    )
    
    db.add(entry)
    
    # Update dictionary word count
    dictionary.word_count += 1
    dictionary.updated_at = datetime.now()
    
    db.commit()
    db.refresh(entry)
    
    return entry

@router.get("/dictionaries/{dict_id}/entries", response_model=List[DictionaryEntryResponse])
async def get_dictionary_entries(
    dict_id: int,
    word_type: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get entries from dictionary"""
    
    query = db.query(DictionaryEntry).filter(DictionaryEntry.dictionary_id == dict_id)
    
    if word_type:
        query = query.filter(DictionaryEntry.word_type == word_type)
    
    if search:
        query = query.filter(DictionaryEntry.word.ilike(f"%{search}%"))
    
    return query.order_by(DictionaryEntry.word).limit(limit).all()

# Context Template Management
@router.post("/templates", response_model=ContextTemplateResponse)
async def create_context_template(
    template_data: ContextTemplateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create context template"""
    
    template = ContextTemplate(
        name=template_data.name,
        description=template_data.description,
        template_text=template_data.template_text,
        variables=template_data.variables,
        use_case=template_data.use_case,
        category=template_data.category,
        priority=template_data.priority
    )
    
    db.add(template)
    db.commit()
    db.refresh(template)
    
    return template

@router.get("/templates", response_model=List[ContextTemplateResponse])
async def get_context_templates(
    use_case: Optional[str] = None,
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get context templates"""
    
    query = db.query(ContextTemplate).filter(ContextTemplate.is_active == True)
    
    if use_case:
        query = query.filter(ContextTemplate.use_case == use_case)
    if category:
        query = query.filter(ContextTemplate.category == category)
    
    return query.order_by(desc(ContextTemplate.priority), ContextTemplate.name).all()

# Context Generation
@router.post("/generate-context")
async def generate_processing_context(
    request: ContextGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate context for Gemini processing"""
    
    try:
        # Get dictionaries
        dict_query = db.query(Dictionary).filter(Dictionary.is_active == True)
        if request.dictionaries:
            dict_query = dict_query.filter(Dictionary.id.in_(request.dictionaries))
        if request.category:
            dict_query = dict_query.filter(Dictionary.category == request.category)
        
        dictionaries = dict_query.order_by(desc(Dictionary.priority)).all()
        
        # Get dictionary entries
        dict_ids = [d.id for d in dictionaries]
        entries = db.query(DictionaryEntry).filter(
            DictionaryEntry.dictionary_id.in_(dict_ids),
            DictionaryEntry.is_active == True
        ).order_by(desc(DictionaryEntry.correction_weight)).limit(request.max_words).all()
        
        # Get templates
        template_query = db.query(ContextTemplate).filter(
            ContextTemplate.is_active == True,
            ContextTemplate.use_case == request.use_case
        )
        if request.templates:
            template_query = template_query.filter(ContextTemplate.id.in_(request.templates))
        
        templates = template_query.order_by(desc(ContextTemplate.priority)).all()
        
        # Generate context
        service = GeminiContextService()
        result = service.generate_context(dictionaries, entries, templates, request)
        
        # Save processing context
        context_record = ProcessingContext(
            context_name=f"{request.use_case}_{request.category or 'general'}_{int(time.time())}",
            context_data=result["gemini_context"],
            dictionaries_used=[d.id for d in dictionaries],
            templates_used=[t.id for t in templates],
            word_count=result["statistics"]["word_count"],
            context_size=result["statistics"]["context_size"],
            generation_time=result["statistics"]["processing_time"]
        )
        
        db.add(context_record)
        db.commit()
        db.refresh(context_record)
        
        return {
            "context_id": context_record.id,
            "gemini_context": result["gemini_context"],
            "statistics": result["statistics"],
            "dictionaries_used": len(dictionaries),
            "entries_included": len(entries),
            "templates_used": len(templates)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Context generation failed: {str(e)}")

@router.get("/contexts")
async def get_processing_contexts(
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get generated processing contexts"""
    
    contexts = db.query(ProcessingContext).order_by(
        desc(ProcessingContext.created_at)
    ).limit(limit).all()
    
    return [
        {
            "id": ctx.id,
            "context_name": ctx.context_name,
            "word_count": ctx.word_count,
            "context_size": ctx.context_size,
            "dictionaries_used": len(ctx.dictionaries_used or []),
            "templates_used": len(ctx.templates_used or []),
            "generation_time": ctx.generation_time,
            "used_in_processing": ctx.used_in_processing,
            "success_rate": ctx.success_rate,
            "created_at": ctx.created_at,
            "last_used": ctx.last_used
        }
        for ctx in contexts
    ]

@router.get("/stats")
async def get_dictionary_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dictionary system statistics"""
    
    total_dictionaries = db.query(Dictionary).count()
    active_dictionaries = db.query(Dictionary).filter(Dictionary.is_active == True).count()
    total_words = db.query(func.sum(Dictionary.word_count)).scalar() or 0
    total_templates = db.query(ContextTemplate).count()
    total_contexts = db.query(ProcessingContext).count()
    
    # Category breakdown
    categories = db.query(
        Dictionary.category,
        func.count(Dictionary.id).label('count'),
        func.sum(Dictionary.word_count).label('words')
    ).group_by(Dictionary.category).all()
    
    return {
        "dictionaries": {
            "total": total_dictionaries,
            "active": active_dictionaries,
            "total_words": total_words
        },
        "templates": {
            "total": total_templates
        },
        "contexts": {
            "generated": total_contexts
        },
        "categories": [
            {
                "category": cat.category,
                "dictionaries": cat.count,
                "words": cat.words or 0
            }
            for cat in categories
        ]
    }
