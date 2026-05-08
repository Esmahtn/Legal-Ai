"""
Database Session Yönetimi
Async SQLite bağlantısı ve session factory
"""
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.config import get_settings

settings = get_settings()

# Async SQLite engine oluştur
async_engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # SQL loglarını göster (debug modunda)
    future=True
)

# Async session factory
async_session_maker = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    """Tüm modeller için base class"""
    pass


async def get_db() -> AsyncSession:
    """
    Dependency injection için async database session generator.
    FastAPI route'larında kullanılır.
    
    Kullanım:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Initialize database - create all tables"""
    from app.models import User, Document, Sentence, SentenceAnalysis, DocumentSummary
    
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
