"""
Pydantic Schemas for Aegis AI configurations validation.
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class SettingBase(BaseModel):
    """Configuration schemas properties."""
    key: str = Field(..., max_length=128)
    value: str = Field(...)
    description: Optional[str] = Field(None, max_length=255)


class SettingCreate(SettingBase):
    """Pydantic model representing schema used to create setting keys."""
    pass


class SettingUpdate(BaseModel):
    """Pydantic model representing schema used to modify configuration values."""
    value: str = Field(...)


class SettingResponse(SettingBase):
    """Pydantic model returning system setting states."""
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
