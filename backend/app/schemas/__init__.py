"""
Pydantic schemas for API request/response validation
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


# ============= Authentication Schemas =============

class UserRegister(BaseModel):
    """User registration request"""
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=6, max_length=100)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    """User login request"""
    username: str
    password: str


class Token(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """User information response"""
    id: int
    username: str
    full_name: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Document Schemas =============

class DocumentUploadResponse(BaseModel):
    """Response after document upload"""
    document_id: int
    filename: str
    status: str
    message: str


class DocumentListItem(BaseModel):
    """Document item in list"""
    id: int
    filename: str
    upload_date: datetime
    status: str
    total_sentences: Optional[int] = None
    risk_count: Optional[int] = None
    
    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """List of documents response"""
    documents: List[DocumentListItem]
    total: int
    page: int
    limit: int


class DocumentResponse(BaseModel):
    """Full document details"""
    id: int
    filename: str
    upload_date: datetime
    status: str
    total_sentences: Optional[int]
    risk_count: Optional[int]
    user_id: int
    
    class Config:
        from_attributes = True


# ============= Sentence & Analysis Schemas =============

class SentenceAnalysisResponse(BaseModel):
    """Sentence analysis details"""
    explanation: str
    confidence: float
    
    class Config:
        from_attributes = True


class SentenceResponse(BaseModel):
    """Sentence with analysis"""
    id: int
    text: str
    sequence_number: int
    bert_risk_score: float
    risk_flag: bool
    analysis: Optional[SentenceAnalysisResponse] = None
    
    class Config:
        from_attributes = True


class DocumentSummaryResponse(BaseModel):
    """Document summary"""
    risky_summary: str
    safe_summary: str
    total_sentences: int
    risky_sentences: int
    safe_sentences: int
    
    class Config:
        from_attributes = True


class AnalysisResponse(BaseModel):
    """Complete analysis response"""
    document_id: int
    filename: str
    status: str
    sentences: List[SentenceResponse]
    summary: Optional[DocumentSummaryResponse] = None


class RegenerateSummaryRequest(BaseModel):
    """Request to regenerate summary"""
    pass  # No parameters needed, just trigger


class RegenerateSummaryResponse(BaseModel):
    """Response after regenerating summary"""
    risky_summary: str
    safe_summary: str
    message: str
