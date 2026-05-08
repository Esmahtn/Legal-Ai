from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
# İSİM ÇAKIŞMASINI ÇÖZEN IMPORTLAR:
from app.models.user import User as DBUser          
from app.schemas.user import UserCreate, UserLogin, User as UserSchema
from app.utils.auth import get_password_hash, verify_password, create_access_token

router = APIRouter()

# response_model=UserSchema diyerek Pydantic şemasını kullanıyoruz
@router.post("/register", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    # 1. Kullanıcı adı kontrolü (DBUser tablosundan)
    result = await db.execute(select(DBUser).where(DBUser.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Bu kullanıcı adı zaten alınmış.")

    # 2. Şifre hashleme
    hashed_pw = get_password_hash(user_data.password)

    # 3. Kayıt (DBUser nesnesi ile)
    new_user = DBUser(
        username=user_data.username,
        hashed_password=hashed_pw,
        full_name=user_data.full_name
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return new_user

@router.post("/login")
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    # 1. Kullanıcıyı bul
    result = await db.execute(select(DBUser).where(DBUser.username == login_data.username))
    user = result.scalar_one_or_none()
    
    # 2. Şifre kontrolü
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanıcı adı veya şifre hatalı",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Token ver
    return {
        "access_token": create_access_token(data={"sub": user.username}),
        "token_type": "bearer"
    }