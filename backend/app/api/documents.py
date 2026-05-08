import os
import uuid
import shutil
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.document import Document, DocumentStatus
from app.models.document_summary import DocumentSummary
from app.models.sentence import Sentence
from app.services.analysis_pipeline import get_analysis_pipeline

# Basitleştirilmiş şemaları çekiyoruz
from app.schemas.document import (
    DocumentBase,
    SummaryResponse,
    FullReportResponse,
    AnalysisRow,
    RegenerateSummaryResponse
)

router = APIRouter()
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 1. YÜKLEME
@router.post("/upload", status_code=201)
async def upload_document(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    file_id = str(uuid.uuid4())
    safe_name = file.filename.replace(" ", "_")
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}_{safe_name}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    new_doc = Document(
        user_id=1,
        file_name=file.filename,
        file_path=file_path,
        status=DocumentStatus.PENDING
    )
    db.add(new_doc)
    await db.commit()
    return {"document_id": new_doc.id, "message": "Yüklendi"}

# 2. ANALİZ
@router.post("/{doc_id}/analyze")
async def analyze_document(doc_id: int, bg_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Document).where(Document.id == doc_id))
    doc = res.scalar_one_or_none()
    if not doc: raise HTTPException(404, "Bulunamadı")
    
    pipeline = get_analysis_pipeline()
    bg_tasks.add_task(pipeline.process_document, doc.id, doc.file_path, db)
    return {"message": "Analiz başladı", "status": "PROCESSING"}

# 3. LİSTELEME
@router.get("/", response_model=List[DocumentBase])
async def list_documents(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Document).order_by(Document.created_at.desc()))
    return res.scalars().all()

# 4. FULL RAPOR
@router.get("/{doc_id}/full-report", response_model=FullReportResponse)
async def get_full_report(doc_id: int, db: AsyncSession = Depends(get_db)):
    query = select(Document).where(Document.id == doc_id).options(
        selectinload(Document.sentences).selectinload(Sentence.analysis),
        selectinload(Document.summaries)
    )
    res = await db.execute(query)
    doc = res.scalar_one_or_none()
    
    if not doc: raise HTTPException(404, "Bulunamadı")
    
    summary = doc.summaries[0] if doc.summaries else None
    
    details = []
    for s in doc.sentences:
        details.append(AnalysisRow(
            id=s.id,
            text=s.original_text,
            risk_label=s.analysis.risk_label if s.analysis else None,
            confidence=s.analysis.confidence_score if s.analysis else None
        ))

    return FullReportResponse(
        id=doc.id,
        file_name=doc.file_name,
        status=doc.status,
        created_at=doc.created_at,
        riskli_ozet=summary.riskli_ozet if summary else None,
        detayli_ozet=summary.detayli_ozet if summary else None,
        analysis_details=details
    )

# 5. RİSKLİ ÖZET
@router.get("/{doc_id}/summary/risky", response_model=SummaryResponse)
async def get_risky_summary(doc_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(DocumentSummary).where(DocumentSummary.document_id == doc_id))
    summ = res.scalar_one_or_none()
    if not summ: raise HTTPException(404, "Özet yok")
    return {"document_id": doc_id, "content": summ.riskli_ozet}

# 5B. DETAYLI ÖZET
@router.get("/{doc_id}/summary/detailed", response_model=SummaryResponse)
async def get_detailed_summary(doc_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(DocumentSummary).where(DocumentSummary.document_id == doc_id))
    summ = res.scalar_one_or_none()
    if not summ: raise HTTPException(404, "Özet yok")
    return {"document_id": doc_id, "content": summ.detayli_ozet}

# 5C. ÖZET YENİLEME (YENİ!)
@router.post("/{doc_id}/regenerate-summary", response_model=RegenerateSummaryResponse)
async def regenerate_summary(doc_id: int, db: AsyncSession = Depends(get_db)):
    """
    BERT analizlerini değiştirmeden sadece LLaMA özetlerini yenile
    """
    # Doküman kontrolü
    res = await db.execute(select(Document).where(Document.id == doc_id))
    doc = res.scalar_one_or_none()
    if not doc:
        raise HTTPException(404, "Doküman bulunamadı")
    
    if doc.status != DocumentStatus.COMPLETED:
        raise HTTPException(400, f"Doküman analizi tamamlanmamış. Durum: {doc.status}")
    
    # Pipeline'dan özet yenile
    pipeline = get_analysis_pipeline()
    try:
        result = await pipeline.regenerate_llama_summary(doc_id, db)
        
        return RegenerateSummaryResponse(
            document_id=doc_id,
            riskli_ozet=result["riskli_ozet"],
            detayli_ozet=result["detayli_ozet"],
            message="Özet başarıyla yenilendi",
            regenerated_at=datetime.utcnow()
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, f"Özet yenileme hatası: {str(e)}")

# 6. SİLME
@router.delete("/{doc_id}", status_code=204)
async def delete_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Document).where(Document.id == doc_id))
    doc = res.scalar_one_or_none()
    if not doc: raise HTTPException(404, "Bulunamadı")
    
    try:
        if os.path.exists(doc.file_path): os.remove(doc.file_path)
    except: pass
    
    await db.delete(doc)
    await db.commit()
    return None