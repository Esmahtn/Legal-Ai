"""
Analysis API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database.session import get_db
from app.models.user import User
from app.models.document import Document
from app.models.sentence import Sentence
from app.models.sentence_analysis import SentenceAnalysis
from app.models.document_summary import DocumentSummary
from app.api.dependencies import get_current_user
from app.schemas import (
    AnalysisResponse,
    SentenceResponse,
    SentenceAnalysisResponse,
    DocumentSummaryResponse,
    RegenerateSummaryRequest,
    RegenerateSummaryResponse
)
from app.services.analysis_pipeline import get_analysis_pipeline

router = APIRouter()


@router.get("/{document_id}", response_model=AnalysisResponse)
async def get_analysis(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get analysis results for a document
    
    - **document_id**: Document ID
    
    Returns complete analysis with sentences, risk scores, explanations, and summary
    """
    # Get document with verification it belongs to user
    result = await db.execute(
        select(Document)
        .where(Document.id == document_id, Document.user_id == current_user.id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if document.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Document analysis is not complete. Current status: {document.status}"
        )
    
    # Get sentences with their analyses
    sentences_result = await db.execute(
        select(Sentence)
        .where(Sentence.document_id == document_id)
        .order_by(Sentence.sequence_number)
        .options(selectinload(Sentence.analysis))
    )
    sentences = sentences_result.scalars().all()
    
    # Get document summary
    summary_result = await db.execute(
        select(DocumentSummary).where(DocumentSummary.document_id == document_id)
    )
    doc_summary = summary_result.scalar_one_or_none()
    
    # Format response
    sentence_responses = []
    for sentence in sentences:
        analysis_data = None
        if sentence.analysis:
            analysis_data = SentenceAnalysisResponse(
                explanation=sentence.analysis.llama_explanation,
                confidence=sentence.analysis.confidence_score
            )
        
        sentence_responses.append(SentenceResponse(
            id=sentence.id,
            text=sentence.text,
            sequence_number=sentence.sequence_number,
            bert_risk_score=sentence.bert_risk_score,
            risk_flag=sentence.risk_flag,
            analysis=analysis_data
        ))
    
    summary_data = None
    if doc_summary:
        summary_data = DocumentSummaryResponse(
            risky_summary=doc_summary.risky_summary,
            safe_summary=doc_summary.safe_summary,
            total_sentences=doc_summary.total_sentences,
            risky_sentences=doc_summary.risky_sentences,
            safe_sentences=doc_summary.safe_sentences
        )
    
    return {
        "document_id": document.id,
        "filename": document.filename,
        "status": document.status,
        "sentences": sentence_responses,
        "summary": summary_data
    }


@router.post("/{document_id}/regenerate-summary", response_model=RegenerateSummaryResponse)
async def regenerate_summary(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Regenerate document summary from existing analyzed sentences
    
    - **document_id**: Document ID
    
    Re-runs LLaMA on the BERT-classified sentences to generate new summary
    """
    # Verify document belongs to user
    result = await db.execute(
        select(Document)
        .where(Document.id == document_id, Document.user_id == current_user.id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if document.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot regenerate summary for incomplete analysis"
        )
    
    # Regenerate summary using pipeline
    pipeline = get_analysis_pipeline()
    summary_data = await pipeline.regenerate_summary(document_id, db)
    
    return {
        "risky_summary": summary_data["risky_summary"],
        "safe_summary": summary_data["safe_summary"],
        "message": "Summary regenerated successfully"
    }
