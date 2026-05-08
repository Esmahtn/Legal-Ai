"""
DOCUMENT_SUMMARY Model - Doküman Özet Tablosu
LLaMA 3 tarafından oluşturulan global özetler
"""
from sqlalchemy import Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.document import Document


class DocumentSummary(Base):
    """Doküman özet modeli - LLaMA sonuçları"""
    __tablename__ = "document_summaries"
    
    # Primary Key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign Key
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # One-to-One relationship
        index=True
    )
    
    # LLaMA özetleri
    riskli_ozet: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )  # Sadece label=0 (Yüksek riskli) cümleler için özet
    
    detayli_ozet: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )  # Label=0 ve label=1 (Yüksek + Orta riskli) cümleler için detaylı özet
    
    # İlişkiler
    document: Mapped["Document"] = relationship("Document", back_populates="summaries")
    
    def __repr__(self):
        has_risky = "✓" if self.riskli_ozet else "✗"
        has_detailed = "✓" if self.detayli_ozet else "✗"
        return f"<DocumentSummary(riskli={has_risky}, detayli={has_detailed})>"
