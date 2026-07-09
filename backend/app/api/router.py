"""
Aegis AI Root Routing Orchestration.
Integrates versioned API endpoints and WebSocket listeners.
"""

from fastapi import APIRouter
from app.api.v1.router import api_v1_router
from app.api.websockets.router import ws_router
from app.core.config import settings

# Global router instance
root_router = APIRouter()

# Register versioned HTTP endpoints
root_router.include_router(api_v1_router, prefix=settings.app.api_prefix)

# Register real-time WebSocket endpoints
root_router.include_router(ws_router, prefix=settings.app.websocket_prefix)
