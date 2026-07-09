"""
Pydantic Schemas for Aegis AI memory data transfer validation.
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class MemoryBase(BaseModel):
    """Common properties for a memory item."""
    content: str = Field(..., min_length=1, description="Raw text context of the memory item.")
    category: str = Field("general", description="Category for sorting memories (e.g. workspace, automation).")
    source_uri: Optional[str] = Field(None, description="Optional link to target file/process.")


class MemoryCreate(MemoryBase):
    """Pydantic model representing schema used to create memory records."""
    pass


class MemoryResponse(MemoryBase):
    """Pydantic model returning stored memory records."""
    id: int
    vector_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MemorySearchQuery(BaseModel):
    """Pydantic schema querying the semantic vector database."""
    query: str = Field(..., min_length=1)
    limit: int = Field(5, ge=1, le=50)
    category: Optional[str] = None
