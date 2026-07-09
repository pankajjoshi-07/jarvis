"""
Aegis AI Event Data Models.
Pydantic schemas checking validations on pub/sub payloads.
"""

from typing import Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class EventModel(BaseModel):
    """Event base validation model."""
    event_id: str
    event_type: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    payload: Dict[str, Any] = Field(default_factory=dict)
    sender: Optional[str] = None
