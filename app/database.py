from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from dotenv import load_dotenv
import os

load_dotenv()  # загружает .env из корня проекта

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:password@localhost:5432/fever_club"
)

engine = create_async_engine(DATABASE_URL, pool_size=10, max_overflow=5, echo=False)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


async def get_db():
    """FastAPI dependency — даёт сессию и закрывает её после запроса."""
    async with AsyncSessionLocal() as session:
        yield session


async def close_engine():
    """Вызывается при завершении приложения."""
    await engine.dispose()
