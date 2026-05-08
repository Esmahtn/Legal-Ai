"""
Uygulama Yapılandırması
pydantic-settings ile environment variable yönetimi
"""
from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    """Environment variable'lardan yüklenen uygulama ayarları"""
    
    # Veritabanı
    DATABASE_URL: str = "sqlite+aiosqlite:///./legal_risk.db"
    
    # JWT Ayarları
    JWT_SECRET_KEY: str = "your-super-secret-key-change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Upload Ayarları
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    
    # Uygulama Ayarları
    APP_NAME: str = "Legal Risk Analysis API"
    DEBUG: bool = True
    
    # AI Modelleri
    SPACY_MODEL: str = "tr_core_news_lg"  # veya "en_core_web_lg"
    
    # Pydantic v2 configuration
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # Ignore extra fields from .env
        case_sensitive=True
    )


# Singleton
_settings = None

def get_settings() -> Settings:
    """
    Settings için singleton pattern.
    Cache'lenmiş settings instance'ını döndürür.
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
