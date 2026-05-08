"""
Auth Utils
SHA-256 Hashleme ve JWT Token işlemleri.
"""
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from jose import jwt, JWTError
from app.config import get_settings

settings = get_settings()

SECRET_KEY = settings.JWT_SECRET_KEY
ALGORITHM = settings.JWT_ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES  # 1 Gün

def get_password_hash(password: str) -> str:
    """Şifreyi SHA-256 ile hashler."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Şifre kontrolü."""
    return get_password_hash(plain_password) == hashed_password

def create_access_token(data: dict) -> str:
    """JWT Token üretir."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str) -> Optional[dict]:
    """
    JWT Token'ı çözer ve içindeki veriyi (payload) okur.
    Dependencies.py bu fonksiyonu arıyor!
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None