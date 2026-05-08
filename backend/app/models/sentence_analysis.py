"""
SENTENCE_ANALYSIS Model
Sadece BERT sınıflandırma sonuçlarını (Risk Etiketi ve Güven Skoru) saklar.
"""
from sqlalchemy import Integer, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from app.database import Base

# Tip kontrolü için Sentence modelini referans veriyoruz
if TYPE_CHECKING:
    from app.models.sentence import Sentence

class SentenceAnalysis(Base):
    """
    BERT modelinden gelen teknik analiz sonuçlarını tutan tablo.
    """
    __tablename__ = "sentence_analysis"
    
    # Primary Key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign Key: Her analiz mutlaka bir cümleye bağlıdır.
    sentence_id: Mapped[int] = mapped_column(
        ForeignKey("sentences.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # 1:1 İlişki
        index=True    # Hızlı sorgulama için
    )
    
    # BERT Analiz Sonuçları
    # 0: Yüksek Risk, 1: Orta Risk, 2: Güvenli
    risk_label: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Modelin tahmine olan güven oranı (Örn: 0.9854)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Relationship: Sentence modeliyle karşılıklı bağlantı
    sentence: Mapped["Sentence"] = relationship("Sentence", back_populates="analysis")

    def __repr__(self):
        return f"<SentenceAnalysis(id={self.id}, risk={self.risk_label}, score={self.confidence_score:.4f})>"