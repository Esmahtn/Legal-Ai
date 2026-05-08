# 🏛️ AI Destekli Hukuki Sözleşme Risk Analiz Sistemi

**BERT ve LLaMA 3 ile Türkçe sözleşmelerdeki riskli maddeleri otomatik tespit edip özetleyen yapay zeka sistemi**

---

## 📖 Proje Hakkında

Bu proje, yapay zeka ve doğal dil işleme teknolojilerini kullanarak hukuki sözleşmelerdeki potansiyel riskleri otomatik olarak tespit eden full-stack bir sistemdir. Eğitim ve araştırma amaçlı geliştirilmiştir.

### 🎯 Temel Özellikler

- 📄 **PDF Analizi**: Sözleşme PDF'lerini otomatik işleme
- 🤖 **BERT Sınıflandırma**: Fine-tuned Türkçe BERT modeli ile 3 seviyeli risk tespiti
  - Yüksek Risk (Label 0)
  - Orta Risk (Label 1)
  - Güvenli (Label 2)
- 🧠 **LLaMA 3 Özet**: Ollama ile yerel LLM entegrasyonu, riskli maddelerin Türkçe özetlenmesi
- 📊 **Modern Dashboard**: React/Next.js tabanlı kullanıcı arayüzü
- 🔐 **Güvenli API**: JWT authentication ile korumalı REST API

---

## 🏗️ Sistem Mimarisi

### Frontend
Modern React/Next.js dashboard ile kullanıcı arayüzü. shadcn/ui bileşenleri ve TailwindCSS kullanılarak responsive tasarım.

### Backend  
FastAPI ile RESTful API. JWT authentication, PDF işleme, BERT sınıflandırma ve LLaMA özet üretimi pipeline'ı.

### Veritabanı
SQLite ile asenkron veritabanı işlemleri. SQLAlchemy ORM kullanımı.

---

## 🚀 Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.10+
- Node.js 18+
- Ollama (LLaMA 3 için)

---

### 1️⃣ Backend Kurulumu

```bash
cd backend

# Virtual environment oluştur
python -m venv venv

# Aktive et
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

# Bağımlılıkları yükle
pip install -r requirements.txt

# spaCy Türkçe modelini indir
python -m spacy download tr_core_news_lg

# Environment variables
cp .env.example .env
# .env dosyasını düzenle (JWT_SECRET_KEY vs.)

# Ollama LLaMA 3 modelini çek
ollama pull llama3

# Sunucuyu başlat
uvicorn app.main:app --reload
```

✅ **Backend Hazır!**
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

### 2️⃣ Frontend Kurulumu

```bash
cd frontend

# Bağımlılıkları yükle
npm install

# Geliştirme sunucusunu başlat
npm run dev
```

✅ **Frontend Hazır!**
- Dashboard: http://localhost:3000

---

## 📡 API Kullanımı

### Authentication

#### Kayıt
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123",
    "full_name": "Test User"
  }'
```

#### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123"
  }'
```

Yanıt:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

---

### Döküman İşlemleri

#### PDF Yükleme
```bash
curl -X POST http://localhost:8000/api/documents/upload \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@sozlesme.pdf"
```

#### Analiz Başlatma
```bash
curl -X POST http://localhost:8000/api/documents/{doc_id}/analyze \
  -H "Authorization: Bearer <TOKEN>"
```

#### Tam Raporu Getirme
```bash
curl http://localhost:8000/api/documents/{doc_id}/full-report \
  -H "Authorization: Bearer <TOKEN>"
```

Yanıt:
```json
{
  "id": 1,
  "file_name": "sozlesme.pdf",
  "status": "completed",
  "riskli_ozet": "Yüksek riskli maddeler özeti...",
  "detayli_ozet": "Detaylı risk analizi...",
  "analysis_details": [
    {
      "text": "Madde metni...",
      "risk_label": 0,
      "confidence": 0.95
    }
  ]
}
```

**Tüm endpoint'ler için**: http://localhost:8000/docs

---

## 🛠️ Teknolojiler

### Backend
| Kategori | Teknoloji |
|----------|-----------|
| Framework | FastAPI |
| Database | SQLite + SQLAlchemy (async) |
| AI/ML | PyTorch, Transformers |
| NLP | spaCy (Turkish) |
| LLM | Ollama (LLaMA 3) |
| PDF İşleme | pdfplumber |
| Authentication | JWT (python-jose) |

### Frontend
| Kategori | Teknoloji |
|----------|-----------|
| Framework | Next.js 15 (App Router) |
| UI Library | React 19 |
| Type Safety | TypeScript |
| Styling | TailwindCSS |
| Components | shadcn/ui |
| Icons | Lucide React |
| State | React Context API |

---

## 🧠 AI Pipeline Detayları

### 1. PDF İşleme
- **Araç**: pdfplumber
- **İşlem**: PDF'ten metin çıkarma
- **Cümle Bölme**: spaCy Türkçe modeli

### BERT Classifier
- **Model**: Fine-tuned Turkish BERT for legal contract risk classification
- **HuggingFace**: [`aykut0/turkish-legal-bert-risk-classifier`](https://huggingface.co/aykut0/turkish-legal-bert-risk-classifier)
- **Otomatik İndirme**: İlk çalıştırmada HuggingFace Hub'dan otomatik indirilir (~422 MB)
- **3-Class Classification**:
  - **Label 0**: Yüksek riskli maddeler
  - **Label 1**: Orta riskli maddeler
  - **Label 2**: Güvenli maddeler

### 3. LLaMA Özet Üretimi
- **Model**: LLaMA 3 (Ollama üzerinden)
- **Input**: Riskli cümleler + özel prompt template
- **Output**: Türkçe özet metni
- **Avantaj**: Tamamen offline, veri gizliliği

### 4. Veritabanı Kayıt
- **ORM**: SQLAlchemy (async)
- **İlişkiler**:
  - Document → Sentences (1:N)
  - Sentence → SentenceAnalysis (1:1)
  - Document → DocumentSummary (1:1)

---

## ⚙️ Yapılandırma

### Backend `.env`
```env
# Database
DATABASE_URL=sqlite+aiosqlite:///./legal_risk.db

# JWT Authentication
JWT_SECRET_KEY=your-super-secret-key-change-this
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Upload
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE_MB=10

# App
APP_NAME=Legal Risk Analysis API
DEBUG=True

# AI
SPACY_MODEL=tr_core_news_lg
```

### Frontend Environment
API URL değişikliği için `lib/analysis-context.tsx`:
```typescript
const API_BASE = "http://localhost:8000"
```

---

## 🎓 Eğitim Amaçlı Kullanım

Bu proje akademik bir çalışma olarak geliştirilmiştir. Öğrenilen konular:

✅ Full-stack AI uygulaması geliştirme  
✅ FastAPI ile modern Python backend  
✅ Next.js ile responsive frontend  
✅ BERT model entegrasyonu  
✅ LLM entegrasyonu (Ollama)  
✅ JWT authentication  
✅ Async database işlemleri  
✅ RESTful API tasarımı  
✅ NLP pipeline tasarımı  

---

- ⚖️ **Hukuki Değer Taşımaz**: Bu sistem profesyonel hukuki danışmanlık yerine geçmez

---

## 🔧 Geliştirme

### Backend Testleri
```bash
cd backend
pytest
```

### Frontend Build
```bash
cd frontend
npm run build
```

### Production Deployment
Backend için:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Frontend için:
```bash
npm run build
npm start
```

---

## 📚 Referanslar

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Hugging Face Transformers](https://huggingface.co/docs/transformers)
- [Ollama](https://ollama.ai/)
- [spaCy Turkish Models](https://spacy.io/models/tr)
- [shadcn/ui](https://ui.shadcn.com/)

---

## 👥 Geliştiriciler

- **Esma Hatun Akbulut** - [@Esmahtn](https://github.com/Esmahtn)
- **Mehmet Aykut Yar** - [@0aykut0](https://github.com/0aykut0)
- **Pelinsu Sağlam** - [@pelinsusaglam](https://github.com/pelinsusaglam)

*Tasarım Dersi Final Projesi*

---


