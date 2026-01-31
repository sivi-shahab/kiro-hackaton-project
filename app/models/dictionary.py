from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Dictionary(Base):
    __tablename__ = "dictionaries"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    category = Column(String(50), default="general")  # general, banking, medical, legal, etc.
    
    # Configuration
    language = Column(String(10), default="id-ID")
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=1)  # Higher priority = more weight in processing
    
    # Statistics
    word_count = Column(Integer, default=0)
    usage_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<Dictionary(name='{self.name}', words={self.word_count})>"

class DictionaryEntry(Base):
    __tablename__ = "dictionary_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    dictionary_id = Column(Integer, nullable=False)
    
    # Word information
    word = Column(String(200), nullable=False)
    pronunciation = Column(String(500))  # Phonetic representation
    definition = Column(Text)
    
    # Context information
    context_tags = Column(JSON)  # ["banking", "formal", "customer_service"]
    usage_examples = Column(JSON)  # List of example sentences
    synonyms = Column(JSON)  # Alternative words
    
    # Audio processing hints
    common_mishears = Column(JSON)  # Common misrecognitions
    correction_weight = Column(Float, default=1.0)  # Weight for correction priority
    
    # Metadata
    word_type = Column(String(50))  # noun, verb, adjective, phrase, acronym
    frequency_score = Column(Float, default=0.0)  # How often this word appears
    confidence_boost = Column(Float, default=0.1)  # Confidence boost when matched
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<DictionaryEntry(word='{self.word}', dict_id={self.dictionary_id})>"

class ContextTemplate(Base):
    __tablename__ = "context_templates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    
    # Template content
    template_text = Column(Text, nullable=False)
    variables = Column(JSON)  # Template variables and their descriptions
    
    # Usage context
    use_case = Column(String(100))  # transcription, gemini_context, correction
    category = Column(String(50))
    
    # Configuration
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=1)
    
    # Statistics
    usage_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<ContextTemplate(name='{self.name}', use_case='{self.use_case}')>"

class ProcessingContext(Base):
    __tablename__ = "processing_contexts"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Context information
    context_name = Column(String(100), nullable=False)
    context_data = Column(JSON, nullable=False)  # Generated context for Gemini
    
    # Source information
    dictionaries_used = Column(JSON)  # List of dictionary IDs used
    templates_used = Column(JSON)  # List of template IDs used
    
    # Processing metadata
    word_count = Column(Integer)
    context_size = Column(Integer)  # Size in characters
    generation_time = Column(Float)
    
    # Usage tracking
    used_in_processing = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    last_used = Column(DateTime)
    
    def __repr__(self):
        return f"<ProcessingContext(name='{self.context_name}', size={self.context_size})>"
