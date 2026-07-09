"""
Aegis AI WebSocket router handlers.
Establishes connection endpoints to handle client telemetry and streaming loops.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.api.websockets.connection_manager import ws_manager
import logging

logger = logging.getLogger(__name__)

ws_router = APIRouter()


@ws_router.websocket("/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint broadcasting real-time system usage parameters (CPU, memory, logs).
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            # Client keeps channel active sending heartbeats
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await ws_manager.send_personal_message({"type": "pong"}, websocket)
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
        logger.info("Telemetry client disconnected.")
    except Exception as e:
        ws_manager.disconnect(websocket)
        logger.error("WebSocket error: %s", str(e))
