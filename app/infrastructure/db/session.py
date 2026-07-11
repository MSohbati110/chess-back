from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, Boolean

# from databases import Database

from app.core.config import settings

DATABASE_URL = f"postgresql+asyncpg://{settings.postgres_user}:{settings.postgres_password}@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"

# database = Database(DATABASE_URL)

engine = create_async_engine(
  DATABASE_URL,
  echo=settings.db_echo,
  pool_size=20,
  max_overflow=0,
  pool_pre_ping=True
)
Base = declarative_base()
async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

class TenantSetting(Base):
  __tablename__ = "tenant_setting"

  id = Column(Integer, primary_key=True)
  phone = Column(String)
  sms_provider = Column(String)
  is_active = Column(Boolean) 

async def get_session():
  async with async_session() as session:
    yield session

session_dep = Annotated[AsyncSession, Depends(get_session)]
