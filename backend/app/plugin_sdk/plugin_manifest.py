"""
Aegis AI Plugin Manifest schema.
Validates plugin manifest JSON properties files.
"""

from typing import Dict, Any
from pydantic import BaseModel, Field


class PluginManifestModel(BaseModel):
    """Pydantic model representing expected values in manifest files."""
    id: str = Field(..., max_length=64)
    name: str = Field(..., max_length=128)
    version: str = Field(..., max_length=32)
    entry_point: str = Field(..., max_length=255)
    permissions: list[str] = Field(default_factory=list)
