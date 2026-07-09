"""
Aegis AI Database Interface Module.
Handles creation of SQLAlchemy engine and database connection sessions.
Uses SQLite in WAL (Write-Ahead Logging) mode to support concurrent read and write operations.
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from app.core.config import settings

# Engine configuration split for SQLite vs other databases to prevent pool type errors
if settings.database.url.startswith("sqlite"):
    engine = create_engine(
        settings.database.url,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(
        settings.database.url,
        pool_size=settings.database.pool_size,
        max_overflow=settings.database.max_overflow,
    )

# Activate Write-Ahead Logging for SQLite databases
if settings.database.url.startswith("sqlite"):
    with engine.connect() as conn:
        conn.exec_driver_sql("PRAGMA journal_mode=WAL;")
        conn.exec_driver_sql("PRAGMA synchronous=NORMAL;")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a transactional database session.
    Closes the session after handling requests.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
