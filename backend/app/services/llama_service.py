import ollama
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

class LlamaService:
    def __init__(self, model_name: str = "llama3"):
        self.model_name = model_name
        base_dir = Path(__file__).parent.parent
        self.prompt_path = base_dir / "ai" / "prompts" / "llama_summary_prompt.txt"

    def _load_prompt_template(self) -> str:
        """Hukuki sadeleştirme prompt şablonunu yükle"""
        if self.prompt_path.exists():
            with open(self.prompt_path, "r", encoding="utf-8") as f:
                return f.read().strip()
        else:
            logger.warning(f"Prompt dosyası bulunamadı: {self.prompt_path}")
            return ""
            

    async def generate_summary(self, sentences: list, task_type: str) -> str:
        if not sentences:
            return "İlgili kategoride madde bulunamadı."

        combined_text = "\n".join(sentences)
    
        if task_type == "riskli":
            baslik = "Yüksek Riskli Maddeler Özeti"
        else:
            baslik = "Detaylı Risk Analizi (Yüksek ve Orta Riskli Maddeler)"

        prompt_template = self._load_prompt_template()
        final_prompt = prompt_template.replace("{BASLIK}", baslik).replace("{CUMLELER}", combined_text)

        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {
                        'role': 'user',
                        'content': final_prompt
                    }
                ],
                options={
                    "temperature": 0.2,
                    "num_ctx": 4096
                }
            )
            return response['message']['content'].strip()
        except Exception as e:
            logger.error(f"LLaMA Hatası: {e}")
            return "Özet oluşturulamadı."

_llama = None
def get_llama_service():
    global _llama
    if _llama is None:
        _llama = LlamaService()
    return _llama