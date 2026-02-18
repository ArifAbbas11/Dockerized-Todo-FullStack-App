from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.pool import QueuePool
from pydantic_settings import BaseSettings
import os

class DatabaseSettings(BaseSettings):
    database_url: str = os.getenv("DATABASE_URL", "")
    pool_size: int = 10
    max_overflow: int = 20
    pool_timeout: int = 30
    pool_recycle: int = 3600

settings = DatabaseSettings()

# Create engine with connection pooling
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=settings.pool_size,
    max_overflow=settings.max_overflow,
    pool_timeout=settings.pool_timeout,
    pool_recycle=settings.pool_recycle,
    echo=False
)

def init_db():
    """Initialize database - create all tables"""
    from .models.reminder import Reminder  # Import models to register them
    SQLModel.metadata.create_all(engine)

def get_session():
    """Get database session"""
    with Session(engine) as session:
        yield session
