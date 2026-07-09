"""
Aegis AI Optical Character Recognition Service.
Utilizes EasyOCR to locally extract text elements and coordinates from screen captures.
"""

from typing import List, Dict, Any, Tuple
from app.core.config import settings


class EasyOCRService:
    """
    OCR visual reader service.
    Extracts text strings and dimensions from screenshot images.
    """

    def __init__(self) -> None:
        """Initializes OCR engines."""
        self.languages = settings.vision.ocr_languages
        self.use_gpu = settings.vision.easyocr_gpu
        # Boilerplate: self.reader = easyocr.Reader(self.languages, gpu=self.use_gpu)

    def extract_text_from_image(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Parses screenshot files and returns lists of text structures and bounding boxes.
        """
        # Stub implementation
        return [
            {
                "text": "File",
                "confidence": 0.99,
                "box": {"x_min": 10, "y_min": 5, "x_max": 40, "y_max": 25}
            },
            {
                "text": "Edit",
                "confidence": 0.98,
                "box": {"x_min": 50, "y_min": 5, "x_max": 80, "y_max": 25}
            }
        ]
