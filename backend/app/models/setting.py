"""
Aegis AI Runtime Settings Model.
Stores active configurations in the local SQLite file.
"""

from sqlalchemy import Column, String, Text
from app.models.base import BaseModel


class SettingModel(BaseModel):
    """
    Key-Value configuration persistence table.
    Ensures state updates can be pushed and parsed at runtime.
    """
    __tablename__ = "settings"

    key = Column(String(128), primary_key=True, index=True)
    value = Column(Text, nullable=False)
    description = Column(String(255), nullable=True)
