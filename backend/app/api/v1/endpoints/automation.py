"""
Aegis AI Automation Endpoint Handlers.
Exposes REST endpoints to trigger pyautogui, win32, and ui_automation actions.
"""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.core.di import inject
from app.services.automation.pyautogui_service import PyAutoGUIService
from app.services.automation.process_service import ProcessService

router = APIRouter()


class ClickRequest(BaseModel):
    """Pydantic model click arguments."""
    x: int
    y: int


class WriteRequest(BaseModel):
    """Pydantic keyboard text arguments."""
    text: str


@router.post("/click")
async def trigger_mouse_click(
    req: ClickRequest,
    pyautogui_srv: PyAutoGUIService = Depends(inject(PyAutoGUIService))
):
    """
    Moves OS cursor to requested coordinates and clicks.
    """
    pyautogui_srv.move_and_click(req.x, req.y)
    return {"status": "success", "coordinates": (req.x, req.y)}


@router.post("/type")
async def trigger_keyboard_typing(
    req: WriteRequest,
    pyautogui_srv: PyAutoGUIService = Depends(inject(PyAutoGUIService))
):
    """
    Simulates string inputs character typing.
    """
    pyautogui_srv.type_text(req.text)
    return {"status": "success", "length": len(req.text)}


@router.get("/processes")
async def fetch_running_processes(
    proc_srv: ProcessService = Depends(inject(ProcessService))
):
    """
    Exposes process telemetry list.
    """
    return {"processes": proc_srv.get_running_processes()}
