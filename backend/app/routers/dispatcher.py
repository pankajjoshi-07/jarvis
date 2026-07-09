"""
Aegis Central Intent Dispatcher.
Routes user query intents to the correct router handlers.
"""

from typing import Any
from app.voice.intent_router import Intent
from app.routers import ai_router, browser_router, file_router, vision_router, desktop_router
from app.voice import command_router

def dispatch(intent: Intent, text: str) -> Any:
    """
    Dispatches matched intent to target router actions.
    """
    if intent == Intent.SYSTEM_COMMAND:
        return command_router.route_command(text)
    elif intent == Intent.BROWSER_SEARCH:
        return browser_router.search(text)
    elif intent == Intent.BROWSER_AUTOMATION:
        return browser_router.search(text)
    elif intent == Intent.DESKTOP_CONTROL:
        return desktop_router.route_desktop_command(text)
    elif intent == Intent.AI_CHAT:
        return ai_router.chat(text)
    elif intent == Intent.FILE_OPERATION:
        return file_router.execute(text)
    elif intent == Intent.VISION:
        return vision_router.describe_screen(text)
    return False
