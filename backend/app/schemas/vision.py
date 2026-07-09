"""
Pydantic Schemas for Aegis AI Vision and OCR.
"""

from typing import List, Tuple, Optional
from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    """Represents a coordinate segment on screen."""
    x_min: int
    y_min: int
    x_max: int
    y_max: int


class OCRResultItem(BaseModel):
    """Structured OCR detection item."""
    text: str
    confidence: float
    box: BoundingBox


class ScreenOCRResponse(BaseModel):
    """Pydantic return containing details of screenshot parsing."""
    screenshot_path: str
    resolution: Tuple[int, int]
    items: List[OCRResultItem]


class VisualSearchRequest(BaseModel):
    """Pydantic request query mapping visual features."""
    template_image_path: str = Field(..., description="Absolute path of the target image template to find.")
    threshold: float = Field(0.8, ge=0.0, le=1.0)


class VisualSearchResponse(BaseModel):
    """Pydantic return matching coordinate segments."""
    found: bool
    center_coordinate: Optional[Tuple[int, int]] = None
    bounding_box: Optional[BoundingBox] = None
    confidence: float
