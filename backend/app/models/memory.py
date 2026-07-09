"""
Aegis AI Memory Database Model.
Represents local relational fields of semantic memory items.
Vector dimensions are stored separately in the FAISS index files.
"""

from sqlalchemy import Column, Integer, String, Text
from app.models.base import BaseModel


class MemoryModel(BaseModel):
    """
    Cognitive memory entry database table.
    Tracks context records, FAISS coordinate IDs, and references.
    """
    __tablename__ = "memories"

    id = Column(Integer, primary_key=True, index=True)
    vector_id = Column(String(64), unique=True, index=True, nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(64), index=True, nullable=False)
    source_uri = Column(String(255), nullable=True)
