from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Optional

# En temel model
class DocumentBase(BaseModel):
    id: int
    file_name: str
    status: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# Özet yanıtı
class SummaryResponse(BaseModel):
    document_id: int
    content: Optional[str] = None

# Detaylı analiz satırı
class AnalysisRow(BaseModel):
    id: int
    text: str
    risk_label: Optional[int]
    confidence: Optional[float]

# Full Rapor
class FullReportResponse(DocumentBase):
    riskli_ozet: Optional[str] = None
    detayli_ozet: Optional[str] = None
    analysis_details: List[AnalysisRow] = []

# Özet Yenileme Yanıtı
class RegenerateSummaryResponse(BaseModel):
    document_id: int
    riskli_ozet: Optional[str] = None
    detayli_ozet: Optional[str] = None
    message: str
    regenerated_at: datetime