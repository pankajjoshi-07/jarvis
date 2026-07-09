"""
Aegis AI API v1 Sub-Router Aggregation.
Combines sub-group endpoints (auth, automation, speech, vision, memory, settings, modules).
"""

from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    automation,
    speech,
    vision,
    memory,
    settings,
    modules,
)

# API v1 Router
api_v1_router = APIRouter()

# Register sub-routes
api_v1_router.include_router(auth.router, prefix="/auth", tags=["Identity"])
api_v1_router.include_router(automation.router, prefix="/automation", tags=["OS Automation"])
api_v1_router.include_router(speech.router, prefix="/speech", tags=["Voice and Hearing"])
api_v1_router.include_router(vision.router, prefix="/vision", tags=["Computer Vision"])
api_v1_router.include_router(memory.router, prefix="/memory", tags=["Cognitive Memory"])
api_v1_router.include_router(settings.router, prefix="/settings", tags=["Application Settings"])
api_v1_router.include_router(modules.router, prefix="/modules", tags=["Modules Manager"])
