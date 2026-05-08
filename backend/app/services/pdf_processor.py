"""
PDF İşleme Servisi
PDF dosyalarından metin çıkarır ve spaCy kullanarak cümlelere ayırır.
"""
import io
import re
from typing import List
import pdfplumber


class PDFProcessor:
    """PDF metin çıkarma ve cümle bölümleme işlemleri"""
    
    def __init__(self):
        """Türkçe spaCy modelini başlatır"""
        self.nlp = None
        try:
            import spacy
            try:
                self.nlp = spacy.load("tr_core_news_lg")
                print("Bilgi: spacy 'tr_core_news_lg' yüklendi.")
            except OSError:
                try:
                    self.nlp = spacy.load("tr_core_news_sm")
                    print("Uyarı: 'tr_core_news_lg' bulunamadı, 'tr_core_news_sm' kullanılıyor.")
                except OSError:
                    try:
                        self.nlp = spacy.load("en_core_web_sm")
                    except OSError:
                        print("Uyarı: Hiçbir spaCy modeli bulunamadı, regex moduna geçiliyor.")
                        self.nlp = None
        except Exception as e:
            print(f"Uyarı: spaCy başlatılamadı: {e}")
            self.nlp = None
    
    def extract_text_from_pdf(self, file_bytes: bytes) -> str:
        """
        PDF dosyasının bayt verisinden metni çıkarır
        
        Parametreler:
            file_bytes: Bayt formatında PDF dosyası
            
        Dönüş:
            String olarak çıkarılan metin
        """
        text_content = []
        
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
            
            return "\n".join(text_content)
        
        except Exception as e:
            raise Exception(f"PDF çıkarma hatası: {str(e)}")
    
    def split_into_sentences(self, text: str) -> List[str]:
        """
        Metni spaCy veya yedek regex kullanarak cümlelere böler
        
        Parametreler:
            text: Girdi metni
            
        Dönüş:
            Cümle listesi
        """
        if self.nlp:
            doc = self.nlp(text)
            sentences = []
            for sent in doc.sents:
                sentence_text = sent.text.strip()
                if len(sentence_text) > 10:
                    sentences.append(sentence_text)
            return sentences
        else:
            sentence_endings = re.compile(r'(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ])')
            sentences = sentence_endings.split(text)
            
            cleaned = []
            for sent in sentences:
                sent = sent.strip()
                if len(sent) > 10:
                    cleaned.append(sent)
            
            return cleaned if cleaned else [text]
    
    def process_pdf(self, file_bytes: bytes) -> List[str]:
        """
        Tam PDF işleme süreci: Metni çıkar ve cümlelere böl
        """
        text = self.extract_text_from_pdf(file_bytes)
        sentences = self.split_into_sentences(text)
        return sentences


_pdf_processor = None

def get_pdf_processor() -> PDFProcessor:
    """PDFProcessor tekil örneğini getir veya oluştur"""
    global _pdf_processor
    if _pdf_processor is None:
        _pdf_processor = PDFProcessor()
    return _pdf_processor