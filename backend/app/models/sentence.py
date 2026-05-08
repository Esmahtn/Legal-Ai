"""
SENTENCE Model - Cümle Tablosu
spaCy ile ayrıştırılmış cümleler
"""
from sqlalchemy import Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.document import Document
    from app.models.sentence_analysis import SentenceAnalysis


class Sentence(Base):
    """Cümle modeli"""
    __tablename__ = "sentences"
    
    # Primary Key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign Key
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Cümle bilgileri
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)  # Dokümandaki sıralama
    
    # İlişkiler
    document: Mapped["Document"] = relationship("Document", back_populates="sentences")
    
    analysis: Mapped["SentenceAnalysis"] = relationship(
        "SentenceAnalysis",
        back_populates="sentence",
        uselist=False,  # One-to-One
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Sentence(id={self.id}, order_index={self.order_index})>"
