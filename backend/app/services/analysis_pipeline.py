import logging
import json
import os
from datetime import datetime
from typing import Dict, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.models.document import Document, DocumentStatus
from app.models.sentence import Sentence
from app.models.sentence_analysis import SentenceAnalysis
from app.models.document_summary import DocumentSummary
from app.services.pdf_processor import get_pdf_processor
from app.ai.bert_classifier import get_bert_classifier
from app.services.llama_service import get_llama_service

logger = logging.getLogger(__name__)

# JSON debug dosyaları için klasör
DEBUG_DIR = "llama_debug"
os.makedirs(DEBUG_DIR, exist_ok=True)

def save_llama_debug_json(document_id: int, input_data: Dict, output_data: Dict):
    """LLaMA input ve output'ları JSON dosyalarına kaydet"""
    try:
        # Input JSON
        input_file = os.path.join(DEBUG_DIR, f"llama_input_{document_id}.json")
        with open(input_file, "w", encoding="utf-8") as f:
            json.dump(input_data, f, ensure_ascii=False, indent=2)
        
        # Output JSON
        output_file = os.path.join(DEBUG_DIR, f"llama_output_{document_id}.json")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"📄 LLaMA debug dosyaları kaydedildi: {DEBUG_DIR}")
    except Exception as e:
        logger.warning(f"⚠️ Debug dosyası yazılamadı: {e}")

def add_context_to_risky_sentences(analyzed_data: List[Dict]) -> tuple:
    """
    Riskli cümlelere bağlam ekler - önceki güvenli cümleyi dahil eder
    
    Args:
        analyzed_data: List of {text, label, index}
    
    Returns:
        (label_0_with_context, label_01_with_context)
    """
    label_0_texts = []
    label_01_texts = []
    
    for i, item in enumerate(analyzed_data):
        label = item["label"]
        text = item["text"]
        
        # Riskli cümle (Label 0 veya 1)
        if label in [0, 1]:
            # Önceki cümleyi kontrol et (bağlam için)
            if i > 0:
                prev_item = analyzed_data[i - 1]
                # Önceki cümle güvenli (Label 2) ise bağlam olarak ekle
                if prev_item["label"] == 2:
                    context_text = f"{prev_item['text']}"
                    if label == 0:
                        label_0_texts.append(context_text)
                    label_01_texts.append(context_text)
            
            # Riskli cümleyi ekle
            if label == 0:
                label_0_texts.append(text)
            label_01_texts.append(text)
    
    return label_0_texts, label_01_texts

class AnalysisPipeline:
    def __init__(self):
        self.pdf_processor = get_pdf_processor()
        self.bert_classifier = get_bert_classifier()
        self.llama_service = get_llama_service()

    async def process_document(self, document_id: int, file_path: str, db: AsyncSession) -> Dict:
        logger.info(f"🚀 Analiz hattı tetiklendi. Belge ID: {document_id}")
        
        try:
            # 1. HAZIRLIK & TEMİZLİK
            result = await db.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one()
            document.status = DocumentStatus.PROCESSING
            
            # Eski verileri sil - CASCADE için sıralı silme
            await db.execute(delete(DocumentSummary).where(DocumentSummary.document_id == document_id))
            
            # SentenceAnalysis'i açıkça sil (CASCADE beklemeden)
            await db.execute(
                delete(SentenceAnalysis).where(
                    SentenceAnalysis.sentence_id.in_(
                        select(Sentence.id).where(Sentence.document_id == document_id)
                    )
                )
            )
            
            # En son Sentence'ları sil
            await db.execute(delete(Sentence).where(Sentence.document_id == document_id))
            await db.commit()

            # 2. PDF İŞLEME
            with open(file_path, "rb") as f:
                file_bytes = f.read()
            sentences_text_list = self.pdf_processor.process_pdf(file_bytes)
            
            sentence_objects = []
            for idx, text in enumerate(sentences_text_list):
                sent = Sentence(document_id=document_id, original_text=text, order_index=idx + 1)
                db.add(sent)
                sentence_objects.append(sent)
            
            await db.commit() # ID'ler oluşsun
            for s in sentence_objects: await db.refresh(s)

            # 3. BERT ANALİZİ
            logger.info("🧠 BERT Analizi Başlıyor...")
            bert_results = self.bert_classifier.classify_batch(sentences_text_list)
            
            # Label 0: Yüksek riskli cümleler
            # Label 1: Orta riskli cümleler
            # Label 2: Güvenli cümleler
            
            # Önce tüm analizleri kaydet ve listele
            analyzed_data = []
            for sent_obj, result in zip(sentence_objects, bert_results):
                label = int(result["label"])
                score = float(result["score"])
                
                analyzed_data.append({
                    "text": sent_obj.original_text,
                    "label": label,
                    "index": sent_obj.order_index
                })
                
                analysis = SentenceAnalysis(
                    sentence_id=sent_obj.id,
                    risk_label=label,
                    confidence_score=score
                )
                db.add(analysis)

            # --- KRİTİK CHECKPOINT: BERT SONUÇLARINI KAYDET ---
            # LLaMA hata verse bile bu veriler DB'de kalsın.
            await db.commit()
            logger.info("✅ BERT sonuçları veritabanına kaydedildi.")

            # 4. LLAMA ÖZETLEME (Hata Toleranslı + Bağlam Ekleme)
            try:
                logger.info("🤖 LLaMA Analizi Başlıyor...")
                
                # BAĞLAM EKLE: Riskli cümleden önceki güvenli cümleyi dahil et
                label_0_texts, label_01_texts = add_context_to_risky_sentences(analyzed_data)
                
                # LLaMA'ya gönderilen verileri logla
                logger.info(f"📝 Riskli özet için {len(label_0_texts)} cümle gönderiliyor")
                logger.info(f"📝 Detaylı özet için {len(label_01_texts)} cümle gönderiliyor")
                
                # Riskli özet: Sadece label=0 (Yüksek riskli) cümleler
                riskli_ozet = await self.llama_service.generate_summary(label_0_texts, "riskli")
                # Detaylı özet: label=0 + label=1 (Yüksek + Orta riskli) cümleler
                detayli_ozet = await self.llama_service.generate_summary(label_01_texts, "detayli")

                # JSON Debug Dosyalarını Kaydet
                save_llama_debug_json(
                    document_id,
                    input_data={
                        "timestamp": datetime.now().isoformat(),
                        "document_id": document_id,
                        "riskli_cumleler": label_0_texts,
                        "detayli_cumleler": label_01_texts,
                        "toplam_riskli": len(label_0_texts),
                        "toplam_detayli": len(label_01_texts)
                    },
                    output_data={
                        "timestamp": datetime.now().isoformat(),
                        "document_id": document_id,
                        "riskli_ozet": riskli_ozet,
                        "detayli_ozet": detayli_ozet
                    }
                )

                summary = DocumentSummary(
                    document_id=document_id,
                    riskli_ozet=riskli_ozet,
                    detayli_ozet=detayli_ozet
                )
                db.add(summary)
                await db.commit()
                logger.info("✅ LLaMA Özetleri tamamlandı.")
            except Exception as e:
                logger.error(f"⚠️ LLaMA Hatası (Analiz devam ediyor): {e}")

            # 5. BİTİŞ
            result = await db.execute(select(Document).where(Document.id == document_id))
            doc_final = result.scalar_one()
            doc_final.status = DocumentStatus.COMPLETED
            await db.commit()
            
            logger.info(f"🏁 Analiz Tamamlandı. DocID: {document_id}")
            return {"success": True}

        except Exception as e:
            logger.error(f"❌ Pipeline Kritik Hatası: {str(e)}")
            await db.rollback()
            return {"success": False, "error": str(e)}

    async def regenerate_llama_summary(self, document_id: int, db: AsyncSession) -> Dict:
        """
        BERT analizlerini değiştirmeden sadece LLaMA özetlerini yenile
        """
        logger.info(f"🔄 Özet yenileme başlıyor. DocID: {document_id}")
        
        try:
            # BERT etiketli cümleleri çek
            result = await db.execute(
                select(Sentence, SentenceAnalysis)
                .join(SentenceAnalysis)
                .where(Sentence.document_id == document_id)
                .order_by(Sentence.order_index)
            )
            rows = result.all()
            
            if not rows:
                raise ValueError("BERT analizi bulunamadı")
            
            # Analiz verilerini listele
            analyzed_data = []
            for sentence, analysis in rows:
                analyzed_data.append({
                    "text": sentence.original_text,
                    "label": analysis.risk_label,
                    "index": sentence.order_index
                })
            
            # BAĞLAM EKLE: Riskli cümleden önceki güvenli cümleyi dahil et
            logger.info("🤖 LLaMA yeniden özetliyor (bağlam eklenerek)...")
            label_0_texts, label_01_texts = add_context_to_risky_sentences(analyzed_data)
            
            # LLaMA'ya gönderilen verileri logla
            logger.info(f"📝 Riskli özet için {len(label_0_texts)} cümle gönderiliyor")
            logger.info(f"📝 Detaylı özet için {len(label_01_texts)} cümle gönderiliyor")
            
            # LLaMA ile yeni özetler
            riskli_ozet = await self.llama_service.generate_summary(label_0_texts, "riskli")
            detayli_ozet = await self.llama_service.generate_summary(label_01_texts, "detayli")
            
            # JSON Debug Dosyalarını Kaydet
            save_llama_debug_json(
                document_id,
                input_data={
                    "timestamp": datetime.now().isoformat(),
                    "document_id": document_id,
                    "regeneration": True,
                    "riskli_cumleler": label_0_texts,
                    "detayli_cumleler": label_01_texts,
                    "toplam_riskli": len(label_0_texts),
                    "toplam_detayli": len(label_01_texts)
                },
                output_data={
                    "timestamp": datetime.now().isoformat(),
                    "document_id": document_id,
                    "regeneration": True,
                    "riskli_ozet": riskli_ozet,
                    "detayli_ozet": detayli_ozet
                }
            )
            
            # Özet kaydını güncelle
            result = await db.execute(
                select(DocumentSummary).where(DocumentSummary.document_id == document_id)
            )
            summary = result.scalar_one_or_none()
            
            if summary:
                summary.riskli_ozet = riskli_ozet
                summary.detayli_ozet = detayli_ozet
            else:
                summary = DocumentSummary(
                    document_id=document_id,
                    riskli_ozet=riskli_ozet,
                    detayli_ozet=detayli_ozet
                )
                db.add(summary)
            
            await db.commit()
            await db.refresh(summary)
            
            logger.info("✅ Özet başarıyla yenilendi")
            return {
                "riskli_ozet": summary.riskli_ozet,
                "detayli_ozet": summary.detayli_ozet
            }
            
        except Exception as e:
            logger.error(f"❌ Özet yenileme hatası: {str(e)}")
            await db.rollback()
            raise

_pipeline = None
def get_analysis_pipeline():
    global _pipeline
    if _pipeline is None:
        _pipeline = AnalysisPipeline()
    return _pipeline