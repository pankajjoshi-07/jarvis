"""
Declarative Base class definition for Aegis AI Database Models.
"""

from datetime import datetime
from sqlalchemy import Column, DateTime
from app.core.database import Base


class BaseModel(Base):
    """
    Abstract Model Base extending SQLAlchemy Declarative base.
    Provides standard audit fields for creation and updates.
    """
    __abstract__ = True

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
