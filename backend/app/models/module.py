"""
Aegis AI Extensions Database Model.
Registers external module parameters and toggles.
"""

from sqlalchemy import Column, String, Boolean, JSON
from app.models.base import BaseModel


class ModuleModel(BaseModel):
    """
    Extensions manager database table.
    Tracks module registry toggles, locations, hooks, and metadata.
    """
    __tablename__ = "modules"

    id = Column(String(64), primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    version = Column(String(32), nullable=False)
    description = Column(String(255), nullable=True)
    enabled = Column(Boolean, default=True, nullable=False)
    entry_point = Column(String(255), nullable=False)
    config = Column(JSON, default=dict, nullable=False)
