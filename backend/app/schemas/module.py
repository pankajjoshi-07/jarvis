"""
Pydantic Schemas for Aegis AI dynamic module validations.
"""

from typing import Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class ModuleBase(BaseModel):
    """Common module properties."""
    id: str = Field(..., max_length=64)
    name: str = Field(..., max_length=128)
    version: str = Field(..., max_length=32)
    description: Optional[str] = Field(None, max_length=255)
    enabled: bool = Field(True)
    entry_point: str = Field(..., max_length=255)
    config: Dict[str, Any] = Field(default_factory=dict)


class ModuleCreate(ModuleBase):
    """Pydantic model representing schema used to register new modules."""
    pass


class ModuleUpdate(BaseModel):
    """Pydantic model representing schema used to update module status/configurations."""
    enabled: Optional[bool] = None
    config: Optional[Dict[str, Any]] = None


class ModuleResponse(ModuleBase):
    """Pydantic model returning module states."""
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
