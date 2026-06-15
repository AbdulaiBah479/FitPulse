"""
Database Configuration
PostgreSQL + SQLAlchemy ORM + Dependency Injection
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Load from .env file — NEVER hardcode credentials
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/fitpulse_db"
)

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,      # Auto-reconnect if connection drops
    pool_size=10,            # Max connections in pool
    max_overflow=20,         # Extra connections allowed beyond pool_size
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


def get_db():
    """
    Dependency Injection: Database session generator.
    
    Usage in routes:
        db: Session = Depends(get_db)
    
    Automatically closes session after request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
