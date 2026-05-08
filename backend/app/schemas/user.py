from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Ortak özellikler (Hem girişte hem çıkışta olanlar)
class UserBase(BaseModel):
    username: str
    full_name: Optional[str] = None

# Kayıt olurken (Şifre zorunlu, kısıtlama yok, "1" bile olur)
class UserCreate(UserBase):
    password: str

# Giriş yaparken
class UserLogin(BaseModel):
    username: str
    password: str

# Kullanıcıya cevap dönerken (Şifre GİZLİ, ID ve Tarih var)
class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True