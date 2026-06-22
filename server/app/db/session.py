# Purpose: DB session manager with dynamic multi-DB support
from typing import Generator, Dict, Any
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

# Create engine with connection pooling - now DATABASE_URL is always a string
engine = create_engine(
    settings.DATABASE_URL,  # This is now a string property
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=settings.DEBUG
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for models
Base = declarative_base()

def get_db() -> Generator[Session, None, None]:
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# For multi-database support (optional)
class DatabaseManager:
    """Manage multiple database connections"""
    
    _engines: Dict[str, Any] = {}
    _sessions: Dict[str, sessionmaker] = {}
    
    @classmethod
    def add_engine(cls, name: str, url: str, **kwargs):
        """Add a new database engine dynamically"""
        engine = create_engine(url, **kwargs)
        cls._engines[name] = engine
        cls._sessions[name] = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=engine
        )
        return engine
    
    @classmethod
    def get_session(cls, name: str = "default") -> Session:
        """Get session for a specific database"""
        if name not in cls._sessions:
            raise ValueError(f"Database '{name}' not configured")
        return cls._sessions[name]()
    
    @classmethod
    def get_engine(cls, name: str = "default"):
        """Get engine for a specific database"""
        if name not in cls._engines:
            raise ValueError(f"Database '{name}' not configured")
        return cls._engines[name]

# Initialize default database
DatabaseManager.add_engine("default", settings.DATABASE_URL)