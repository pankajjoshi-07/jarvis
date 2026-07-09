"""
Aegis AI Vision Endpoint Handlers.
Exposes tools for screen OCR parsing and opencv visual templates match.
"""

from fastapi import APIRouter, Depends
from app.core.di import inject
from app.schemas.vision import ScreenOCRResponse, VisualSearchRequest, VisualSearchResponse
from app.services.vision.easyocr_service import EasyOCRService
from app.services.vision.opencv_service import OpenCVService

router = APIRouter()


@router.post("/ocr", response_model=ScreenOCRResponse)
async def parse_screen_ocr(
    easyocr_srv: EasyOCRService = Depends(inject(EasyOCRService))
):
    """
    Triggers screen capture, parses text structures, and outputs details and coordinates.
    """
    result = easyocr_srv.extract_text_from_image("temp_screen.png")
    return ScreenOCRResponse(
        screenshot_path="temp_screen.png",
        resolution=(1920, 1080),
        items=result
    )


@router.post("/search-template", response_model=VisualSearchResponse)
async def locate_template_on_screen(
    req: VisualSearchRequest,
    opencv_srv: OpenCVService = Depends(inject(OpenCVService))
):
    """
    Searches screen coordinates checking match indices.
    """
    result = opencv_srv.find_template_on_screen("temp_screen.png", req.template_image_path, req.threshold)
    return VisualSearchResponse(
        found=result["found"],
        center_coordinate=result["center_coordinate"],
        bounding_box=result["bounding_box"],
        confidence=result["confidence"]
    )
