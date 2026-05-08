"""
BERT Classifier for legal risk analysis
Loads fine-tuned Turkish BERT model from HuggingFace Hub or local directory
"""
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from torch.nn.functional import softmax
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# HuggingFace model identifier
HF_MODEL_NAME = "aykut0/turkish-legal-bert-risk-classifier"

# Local model path (fallback)
CURRENT_FILE_DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_MODEL_PATH = os.path.join(CURRENT_FILE_DIR, "bert_model")

class BERTClassifier:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = None
        self.model = None
        
        self.load_local_model()

    def load_local_model(self):
        """
        Loads fine-tuned BERT model with fallback strategy:
        1. Try loading from local path (if exists)
        2. If not found, download from HuggingFace Hub
        """
        try:
            # Try local model first
            if os.path.exists(LOCAL_MODEL_PATH) and os.listdir(LOCAL_MODEL_PATH):
                logger.info(f"Loading model from local path: {LOCAL_MODEL_PATH}")
                self.tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL_PATH)
                self.model = AutoModelForSequenceClassification.from_pretrained(LOCAL_MODEL_PATH)
                logger.info(f"✅ Local BERT model loaded successfully")
            else:
                # Download from HuggingFace Hub
                logger.info(f"Local model not found. Downloading from HuggingFace: {HF_MODEL_NAME}")
                self.tokenizer = AutoTokenizer.from_pretrained(HF_MODEL_NAME)
                self.model = AutoModelForSequenceClassification.from_pretrained(HF_MODEL_NAME)
                logger.info(f"✅ BERT model downloaded from HuggingFace successfully")
            
            # Move to device and set eval mode
            self.model.to(self.device)
            self.model.eval()
            logger.info(f"Model ready on device: {self.device}")
            
        except Exception as e:
            logger.critical(f"❌ Failed to load model: {e}")
            raise e

    def classify_batch(self, sentences: list) -> list:
        results = []
        for text in sentences:
            try:
                inputs = self.tokenizer(
                    text,
                    return_tensors="pt",
                    truncation=True,
                    padding=True,
                    max_length=256
                ).to(self.device)

                with torch.no_grad():
                    outputs = self.model(**inputs)

                probs = softmax(outputs.logits, dim=1)[0]
                predicted_class_idx = torch.argmax(probs).item()
                confidence = probs[predicted_class_idx].item()

                results.append({
                    "label": predicted_class_idx,
                    "score": round(confidence, 4)
                })
            except Exception as e:
                logger.error(f"Analiz hatası: {e}")
                results.append({"label": 2, "score": 0.0})

        return results

_bert_instance = None
def get_bert_classifier():
    global _bert_instance
    if _bert_instance is None:
        _bert_instance = BERTClassifier()
    return _bert_instance