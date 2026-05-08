"""
Authentication dependencies for FastAPI
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.session import get_db
from app.models.user import User
from app.utils.auth import decode_access_token

# Güvenlik şeması
security = HTTPBearer()

async def get_current_user(
    token: str = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    JWT Token'dan kullanıcıyı bulur.
    """
    # 1. Token'ı çöz (Bize bir Sözlük/Dict döner)
    # Örn: {'sub': 'aykut', 'exp': 12345678}
    payload = decode_access_token(token.credentials)
    
    # 2. Token bozuksa hata ver
    if payload is None or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz Token (Oturum açılamadı)",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Sözlüğün içinden sadece 'username'i al (İşte eksik parça buydu!)
    username = payload["sub"]
    
    # 4. Veritabanında bu kullanıcıyı ara
    result = await db.execute(
        select(User).where(User.username == username)
    )
    user = result.scalar_one_or_none()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanıcı bulunamadı",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user